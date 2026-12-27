"""EverXCloud GPU prices for AI agents: a local (stdio) door to the hosted, read-only MCP server at https://everxcloud.ai/mcp.

Standard library only. Every message of the client is forwarded as it is and the answer is printed back, so the tools are always
the ones of the hosted server. Nothing is stored, no account and no key is used.
"""
import json
import os
import sys
import urllib.error
import urllib.request

__version__ = "0.1.0"
URL = "https://everxcloud.ai/mcp"
TIMEOUT = 30


def _url():
    url = os.environ.get("EVERXCLOUD_MCP_URL", URL)
    if not url.startswith(("https://", "http://localhost", "http://127.0.0.1")):
        raise SystemExit("EVERXCLOUD_MCP_URL must be an https:// address")
    return url


def _messages(body, content_type):
    """The server answers with plain JSON, or with an event stream whose data lines hold the JSON."""
    if "text/event-stream" not in content_type:
        return [json.loads(body)] if body.strip() else []
    out = []
    for event in body.replace("\r\n", "\n").split("\n\n"):
        data = "\n".join(line[5:].lstrip() for line in event.split("\n") if line.startswith("data:"))
        if data:
            out.append(json.loads(data))
    return out


def forward(message, session, opener=urllib.request.urlopen):
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "everxcloud-mcp/" + __version__}
    if session.get("id"):
        headers["Mcp-Session-Id"] = session["id"]
    if session.get("version"):
        headers["MCP-Protocol-Version"] = session["version"]
    request = urllib.request.Request(_url(), data=json.dumps(message).encode("utf-8"), headers=headers, method="POST")
    with opener(request, timeout=TIMEOUT) as answer:
        session["id"] = answer.headers.get("Mcp-Session-Id") or session.get("id")
        replies = _messages(answer.read().decode("utf-8"), answer.headers.get("Content-Type") or "")
    for reply in replies:
        result = reply.get("result") if isinstance(reply, dict) else None
        if isinstance(result, dict) and result.get("protocolVersion"):
            session["version"] = result["protocolVersion"]
    return replies


def serve(source, output, opener=urllib.request.urlopen):
    session = {}
    for line in source:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except ValueError:
            replies = [{"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}]
        else:
            try:
                replies = forward(message, session, opener)
            except (OSError, ValueError) as error:  # network, HTTP status, unreadable answer
                ident = message.get("id") if isinstance(message, dict) else None
                replies = [] if ident is None else [{"jsonrpc": "2.0", "id": ident, "error": {"code": -32000, "message": "EverXCloud MCP server not reachable: %s" % error}}]
        for reply in replies:
            output.write(json.dumps(reply, ensure_ascii=False) + "\n")
            output.flush()


def main():
    if sys.argv[1:] in (["--version"], ["-V"]):
        print("everxcloud-mcp " + __version__)
        return
    if sys.argv[1:]:
        print("usage: everxcloud-mcp   (MCP server over stdio, started by your AI client)\n\n" + __doc__.strip())
        return
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        serve(sys.stdin, sys.stdout)
    except KeyboardInterrupt:
        pass
