# Connect sim4 to your AI client (MCP)

Server URL: `https://sim4agent.com/mcp` (Streamable HTTP). Nothing else to configure: when a tool needs your
account, the client opens the sim4 sign-in page (e-mail code, no password) and asks you to approve the rights:

| Right | What the client may do |
|---|---|
| `fem:read` | read your models, jobs and credit balance (always on) |
| `fem:upload` | upload CAD models |
| `fem:run` | start and cancel jobs, repairs and agent4 questions – **uses credits** |
| `fem:share` | create and revoke share links |

You can untick rights on that page and disconnect the client later at https://sim4agent.com/account →
"Access & keys" → "Connected AI services". `status`, `capabilities`, `list_materials` and `search_materials`
work without sign-in.

## Claude (web, desktop, mobile)

Settings → Connectors → **Add custom connector** → URL `https://sim4agent.com/mcp` → Connect.

## Claude Code

```bash
claude mcp add --transport http sim4 https://sim4agent.com/mcp
# then in Claude Code: /mcp → sim4 → Authenticate
```

## Cursor – `cursor.json` → `~/.cursor/mcp.json` or `.cursor/mcp.json`

## VS Code / GitHub Copilot – `vscode.json` → `.vscode/mcp.json`

## ChatGPT

Settings → Apps & Connectors → Advanced → Developer mode → Create → URL `https://sim4agent.com/mcp`,
authentication **OAuth**.

## Clients without OAuth

Send an API key (https://sim4agent.com/account → "API keys") as header `Authorization: Bearer s4a_…`:

```bash
claude mcp add --transport http sim4 https://sim4agent.com/mcp --header "Authorization: Bearer s4a_..."
```

## Check from the command line (no sign-in needed)

```bash
curl -s https://sim4agent.com/mcp -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"status","arguments":{}}}'
```

`list_tools.mjs` does the same with the official MCP TypeScript SDK and lists all tools.
