import io
import json
import urllib.error

import everxcloud_mcp as m


class Answer(io.BytesIO):
    def __init__(self, body, headers):
        super().__init__(body.encode())
        self.headers = headers


def run(lines, answers):
    seen = []

    def opener(request, timeout):
        seen.append(request)
        a = answers.pop(0)
        if isinstance(a, Exception):
            raise a
        return a

    out = io.StringIO()
    m.serve(io.StringIO("".join(x + "\n" for x in lines)), out, opener)
    return [json.loads(x) for x in out.getvalue().splitlines()], seen


JSON = {"Content-Type": "application/json", "Mcp-Session-Id": "s1"}


def test_json_answer_session_and_version():
    first = '{"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18"}}'
    out, seen = run(['{"jsonrpc":"2.0","id":1,"method":"initialize"}', "", '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'],
                    [Answer(first, JSON), Answer('{"jsonrpc":"2.0","id":2,"result":{}}', {"Content-Type": "application/json"})])
    assert [x["id"] for x in out] == [1, 2]
    assert seen[1].headers["Mcp-session-id"] == "s1" and seen[1].headers["Mcp-protocol-version"] == "2025-06-18"


def test_event_stream_and_notification():
    out, _ = run(['{"jsonrpc":"2.0","id":1,"method":"x"}', '{"jsonrpc":"2.0","method":"notifications/initialized"}'],
                 [Answer('event: message\ndata: {"jsonrpc":"2.0","id":1,"result":{}}\n\n', {"Content-Type": "text/event-stream"}), Answer("", {})])
    assert len(out) == 1 and out[0]["id"] == 1


def test_errors_are_answered_not_raised():
    out, _ = run(["{bad", '{"jsonrpc":"2.0","id":7,"method":"x"}', '{"jsonrpc":"2.0","method":"n"}'], [urllib.error.URLError("down"), urllib.error.URLError("down")])
    assert [x["error"]["code"] for x in out] == [-32700, -32000] and out[1]["id"] == 7
