# everxcloud-mcp

An [MCP](https://modelcontextprotocol.io) server that lets an AI agent find a cloud GPU to rent. It gives the agent the live hourly
prices of [EverXCloud](https://everxcloud.ai/en/developers?utm_source=pypi&utm_medium=social&utm_campaign=mcp), the GPU catalog and the steps to rent.

It is read-only: the agent can look up and compare, it cannot start a GPU or spend money. No account and no API key are needed.
To start GPUs from code, create an API key and use the EverXCloud API ([documentation](https://everxcloud.ai/en/developers?utm_source=pypi&utm_medium=social&utm_campaign=mcp)).

## Questions your agent can answer with it

- What does an NVIDIA B300 cost per hour right now, and in which region is it available?
- Which GPUs can I rent for less than 2 USD an hour?
- Can I rent a share of a GPU instead of a whole card?
- How do I rent one, and is there a subscription? (No: a prepaid balance, billed by the hour.)

## Install

Claude Code:

```bash
claude mcp add everxcloud -- uvx everxcloud-mcp
```

Cursor, Claude Desktop and other clients:

```json
{
  "mcpServers": {
    "everxcloud": { "command": "uvx", "args": ["everxcloud-mcp"] }
  }
}
```

Without uv: `pip install everxcloud-mcp`, then use the command `everxcloud-mcp`.

If your client accepts remote servers, nothing needs to be installed: use `https://everxcloud.ai/mcp` (Streamable HTTP).

## Tools

| Tool | What it returns |
|---|---|
| `list_gpu_prices` | Live prices in USD per GPU-hour, full GPUs and GPU shares, with region and a link to rent. Filters: `gpu`, `region`, `type`, `max_hourly_usd`. |
| `get_gpu_price` | Lowest price of one GPU model per region and rental type. |
| `list_gpu_models` | GPU catalog: name, memory, architecture, vendor. |
| `how_to_rent` | Sign-up link, rental modes, API documentation. |

The same prices for people: [live GPU rental prices](https://everxcloud.ai/en/pricing?utm_source=github&utm_medium=social&utm_campaign=mcp).

## How it works

The package has no dependency. It forwards each message of your AI client to `https://everxcloud.ai/mcp` and prints the answer. Nothing is stored.
`EVERXCLOUD_MCP_URL` changes the address, for tests.

MIT license. Made by EverXCloud, contact@everxcloud.ai.
