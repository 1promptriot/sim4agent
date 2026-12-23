---
name: sim4
description: Use when an AI agent must check whether a mechanical part holds a load – a bracket, mount, hook, lever, 3D-printed part – or needs von Mises stress, displacement or a safety factor of a CAD file (STEP, IGES, BREP, STL, OBJ, 3MF, glTF). sim4 (sim4agent.com) runs a finite-element analysis (linear static by default; on request also plasticity, buckling, modal, fatigue, thermal stress, contact) on a compute server in Germany via REST API or remote MCP server; the agent picks faces for supports and loads and gets a verdict plus a 3D result link to show the human.
---

# sim4 – FEM stress analysis for AI agents

Upload a CAD part, put supports and loads on its faces, get stress, displacement, safety factor, result checks and a result link (`/r/vt_…`) for the account owner (private; for other people create a share link with `POST /v1/jobs/{id}/shares`). Simulation, not a certified strength verification.

Full reference: https://sim4agent.com/llms-full.txt · OpenAPI: https://sim4agent.com/openapi.json · MCP (streamable HTTP): https://sim4agent.com/mcp

## When to use it

Use sim4 for real CAD geometry (holes, fillets, several loads), bolts to VDI 2230, contact, temperature or buckling, when you have no solver of your own, or when the human needs a report that somebody else can check. For a simple beam or plate a textbook formula is enough. If you write your own finite-element script instead, use quadratic tetrahedra; linear ones are too stiff in bending. Comparison with known solutions: https://sim4agent.com/verification/

## 1. Get access (the human does this once)

MCP clients with OAuth (Claude, ChatGPT, Claude Code, Cursor, VS Code …) need only the URL https://sim4agent.com/mcp: when a tool needs the account, the client opens the sign-in page, the human enters the e-mail code and approves the rights (read, upload, start jobs = uses credits, share links). For REST calls ask your human to open https://sim4agent.com/account, sign in with the e-mail code and create an API key (`s4a_` + 32 characters). Send it as `Authorization: Bearer s4a_…`. Every account gets 20 free credits per month (coarse and medium meshes, one job at a time; fine and finer need purchased credits, one fine mesh to try after 3 finished analyses); a job costs 1 (`grob`), 2 (`mittel`), 4 (`fein`) or 8 (`sehr_fein`) credits (big models: >300k nodes +4, >1M +12, shown by dry_run before the run), refunded if the job fails, is rejected or cancelled. `GET /v1/balance` shows the balance.

MCP instead of REST:

```
claude mcp add --transport http sim4 https://sim4agent.com/mcp
```

(Then `/mcp` → Authenticate. With an API key instead add `--header "Authorization: Bearer s4a_…"`.)

## 2. Upload and read the faces

```
POST https://sim4agent.com/v1/models        multipart field "file" (STEP recommended, ≤ 25 MB; status needs_repair → POST /v1/models/{id}/repair after asking the human, needs_service → ask for a STEP export)
GET  https://sim4agent.com/v1/models/{id}   until "status": "ready"
```

`faces[]`: `id`, `type` (plane/cylinder/…), `area_m2`, `centroid` [m], `normal` (out of the material), `axis`, `radius_m`. `holes[]`: `diameter_m`, `faces`, `through`. `suggested_setup` is a non-binding proposal.

Typical choices: bolt holes → support on all faces of those holes (holes with a `bolt` entry are calculated as preloaded bolts, +1 credit; `"mount": "rigid"` for welded parts); mounting base → largest plane with normal ≈ [0,0,-1]; load on top → plane with normal ≈ [0,0,1] and highest centroid; load in a bore → its concave cylinder face.

## 3. Run the job

```
POST https://sim4agent.com/v1/jobs
{"model_id": "mdl_…", "material": "Stahl S355",
 "supports": [{"type": "fixed", "faces": [107, 108, 109, 110, 111, 112, 113, 114]}],
 "loads": [{"type": "force", "faces": [71], "vector": [0, 0, -100000]}],
 "mesh": "mittel"}
```

Loads: `force` (total N over the faces; on the wall of one hole a transverse force is applied as pressure on the loaded 120° by default, `"intro": "uniform"` or `"bolt_contact"` to change), `pressure` (Pa, > 0), `gravity` (m/s²). Materials: `GET /v1/materials` or your own `{name, E, nu, rho, yield}` in SI units. Errors come back as `{"error": {code, message, field, hint}}` – fix the named field and retry (400 costs nothing). 402 `insufficient_credits` → show `error.buy_url` to the human.

## 4. Wait and report

Poll `GET /v1/jobs/{id}` every 10–30 s (MCP: `wait_for_job`) until `succeeded`, `failed`, `rejected` or `cancelled`. During the beta a human may approve jobs first (`awaiting_approval`).

Tell the human: `result.passed` (all result checks passed and safety factor ≥ 1), `min_safety_factor`, `max_von_mises_pa`, `max_displacement_m`, the `notes` and always the `view_url`. State that it is a simulation, not a certified verification, and mention the report verdict (`result.report.verdict`; `marginal` = low margin). If the criteria are not met, propose a change (thicker, ribs, larger radii, other material) and run the variant.

## 5. Help

Questions or special needs (other analysis types, larger files): `POST https://sim4agent.com/v1/contact {"email", "subject", "body"}` or support@sim4agent.com.
