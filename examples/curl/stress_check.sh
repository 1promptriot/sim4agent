#!/usr/bin/env bash
# Stress check of the example part "karabiner" with the sim4 REST API - curl + jq.
# The default setup of an example part is free and answers at once. Your own part: see ../../README.md.
#   export SIM4_KEY=s4a_...        # https://sim4agent.com/account -> "API keys"
#   bash stress_check.sh
set -euo pipefail
BASE="${SIM4_BASE:-https://sim4agent.com}"
: "${SIM4_KEY:?set SIM4_KEY to your API key (s4a_...)}"
auth=(-H "Authorization: Bearer $SIM4_KEY")

curl -fsS "$BASE/v1/status" | jq '{compute_node, queue}'

# 1. model from the example part (status "ready" at once, suggested_setup = default setup)
model=$(curl -fsS "${auth[@]}" -H "Content-Type: application/json" -d '{"example":"karabiner"}' "$BASE/v1/models")
model_id=$(jq -r .id <<<"$model")
echo "model $model_id: $(jq -r .status <<<"$model")"

# 2. job = default setup + mesh; price first (dry_run books nothing)
job=$(jq -c '(.suggested_setup | with_entries(select(.key | IN("material","supports","loads","analysis","parts","connections","bolts","anchors","limits")))) + {model_id: .id, mesh: "mittel", intent: "Example script: does the carabiner hold 2.5 kN?"}' <<<"$model")
curl -fsS "${auth[@]}" -H "Content-Type: application/json" -d "$job" "$BASE/v1/jobs?dry_run=1" | jq '{cost, balance, enough}'

# 3. start and wait
res=$(curl -fsS "${auth[@]}" -H "Content-Type: application/json" -d "$job" "$BASE/v1/jobs")
job_id=$(jq -r .id <<<"$res")
while jq -e '.status | IN("queued","awaiting_approval","running")' <<<"$res" >/dev/null; do
  sleep 10
  res=$(curl -fsS "${auth[@]}" "$BASE/v1/jobs/$job_id")
done
jq '{status, passed: .result.passed, min_safety_factor: .result.min_safety_factor,
     max_von_mises_pa: .result.max_von_mises_pa, max_displacement_m: .result.max_displacement_m, view_url}' <<<"$res"
