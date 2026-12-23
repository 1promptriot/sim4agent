# sim4 – FEM stress analysis for AI agents

[sim4](https://sim4agent.com) is a remote MCP server and REST API that lets an AI agent check whether a CAD part
holds a load. The agent uploads a part (STEP recommended; IGES, BREP, STL, OBJ, 3MF, glTF up to 25 MB), picks faces
for supports and loads, and gets von Mises stress, displacement, safety factor, result checks and a 3D result link
for its human. Linear static by default; on request also elastic-plastic, buckling, modal, simplified fatigue,
thermal stress and assemblies with contact and bolt checks (VDI 2230). Computed on a compute server in Germany.

A simulation, not a certified strength verification; supports are idealised.

This repository holds the **public pieces only**: connection examples, the [agent skill](skills/sim4/SKILL.md) and
the [MCP registry entry](server.json). The service itself is not open source.

## When it is useful

An agent can write a finite-element script itself, and for a simple beam a formula is enough. sim4 is meant for real CAD
geometry (holes, fillets, several loads), bolts to VDI 2230, contact, buckling or temperature, for agents without a
computer to install a solver on, and for results that somebody else has to check: every job has a report, a 3D page and
the solver input file. Accuracy: [26 reference cases](https://sim4agent.com/verification/) against closed-form
solutions, NAFEMS benchmarks and published tests.

## Connect an AI client (MCP)

Server URL: **`https://sim4agent.com/mcp`** (Streamable HTTP). No key to copy: when a tool needs your account, the
client opens the sim4 sign-in page (e-mail code, no password) and asks you to approve its rights (read; upload;
start jobs, which uses credits; share links). Disconnect any time in the account under "Connected AI services".

| Client | How |
|---|---|
| Claude (web, desktop, mobile) | Settings → Connectors → Add custom connector → `https://sim4agent.com/mcp` |
| Claude Code | `claude mcp add --transport http sim4 https://sim4agent.com/mcp`, then `/mcp` → Authenticate |
| Claude Code, with skill | `/plugin marketplace add 1promptriot/sim4agent`, then `/plugin install sim4@sim4agent` |
| ChatGPT | Settings → Apps & Connectors → Advanced → Developer mode → Create → URL above, authentication OAuth |
| Cursor | [`examples/mcp/cursor.json`](examples/mcp/cursor.json) → `~/.cursor/mcp.json` |
| VS Code / Copilot | [`examples/mcp/vscode.json`](examples/mcp/vscode.json) → `.vscode/mcp.json` |
| Clients without OAuth | header `Authorization: Bearer s4a_…` (API key from https://sim4agent.com/account) |

More in [`examples/mcp/`](examples/mcp/README.md). Tools: `status`, `capabilities`, `list_materials`,
`search_materials` (these four work without sign-in), `upload_model`, `get_model`, `repair_model`, `create_job`,
`get_job`, `list_jobs`, `wait_for_job`, `cancel_job`, `share_job`, `list_shares`, `revoke_share`, `get_balance`,
`ask_agent4`. Prompts: `check_strength`, `natural_frequencies`, `explain_result`.

## REST examples

Create an API key at https://sim4agent.com/account ("API keys"), then:

```bash
export SIM4_KEY=s4a_...
python examples/python/stress_check.py           # example part "karabiner", default setup – free, answers at once
python examples/python/stress_check.py --file bracket.step                       # lists the faces of your part
python examples/python/stress_check.py --file bracket.step --fixed 3,4 --force 7 --fz -1000 --material "Stahl S355"
```

What the first command printed on 22 Dec 2026 (carabiner, aluminium 7075-T6, 2.5 kN, mesh `mittel`):

```
cost 0 credits, balance 10, enough: True
passed: True  min. safety factor: 1.61588
max. von Mises stress: 311286000 Pa  max. displacement: 0.00101101 m
```

## Credits

Every account gets 20 free credits per month (coarse and medium meshes, one job at a time). Fine and very fine meshes need purchased credits; after 3 finished analyses you get 4 extra credits and one fine mesh to try. A job costs 1 / 2 / 4 / 8 credits (coarse / medium / fine / very fine
mesh, big models more – `dry_run` shows the price first); the three example parts with their default setup are free.
Failed, rejected or cancelled jobs are refunded. Packs: https://sim4agent.com/pricing/

## Links

- Docs: https://sim4agent.com/docs/ · for agents: https://sim4agent.com/llms.txt · OpenAPI: https://sim4agent.com/openapi.json
- Example result without sign-in: https://sim4agent.com/r/?mock=1
- Privacy: https://sim4agent.com/datenschutz/ · Terms: https://sim4agent.com/agb/ · Support: support@sim4agent.com

## License

The code in [`examples/`](examples/) is MIT licensed (see [`examples/LICENSE`](examples/LICENSE)).
Everything else (texts, skill, logo, names) © sim4agent.com, all rights reserved.
