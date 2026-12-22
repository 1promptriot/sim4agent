#!/usr/bin/env python3
"""Stress check of a CAD part with the sim4 REST API (https://sim4agent.com/docs/).

Standard library only (Python 3.8+). Needs an API key: sign in at https://sim4agent.com/account
(e-mail code) and create one under "API keys".

    export SIM4_KEY=s4a_...
    python stress_check.py                       # example part "karabiner", default setup: free, answers at once
    python stress_check.py --file bracket.step   # your own part: prints its faces, then stops (pick faces, see below)
    python stress_check.py --file bracket.step --fixed 3,4 --force 7 --fz -1000 --material "Stahl S355"

A job with your own part uses credits (1-8, shown before the run); the three example parts with their
default setup are free. A simulation, not a certified strength verification.
"""
import argparse, json, os, sys, time, urllib.error, urllib.request, uuid

JOB_FIELDS = ("material", "supports", "loads", "analysis", "parts", "connections", "bolts", "anchors", "limits")
BASE = os.environ.get("SIM4_BASE", "https://sim4agent.com").rstrip("/")
KEY = os.environ.get("SIM4_KEY", "")


def call(method, path, body=None, raw=None, filename=None):
    headers = {"Authorization": f"Bearer {KEY}", "Accept": "application/json",
               "User-Agent": "sim4-example/1.0 (+https://github.com/1promptriot/sim4agent)"}
    data = None
    if raw is not None:  # multipart upload with one file field
        boundary = uuid.uuid4().hex
        data = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\n'
                'Content-Type: application/octet-stream\r\n\r\n').encode() + raw + f"\r\n--{boundary}--\r\n".encode()
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read() or b"{}").get("error", {})
        except ValueError:
            err = {"message": "no JSON answer (blocked by a proxy or firewall?)"}
        sys.exit(f"HTTP {e.code} {err.get('code')}: {err.get('message')} {err.get('hint') or ''}".strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--example", default="karabiner", help="example part: karabiner, mtb or halter (default karabiner)")
    ap.add_argument("--file", help="your own CAD file (STEP recommended) instead of the example")
    ap.add_argument("--fixed", help="face ids of the fixed support, e.g. 3,4")
    ap.add_argument("--force", help="face ids that carry the force, e.g. 7")
    ap.add_argument("--fx", type=float, default=0.0); ap.add_argument("--fy", type=float, default=0.0)
    ap.add_argument("--fz", type=float, default=0.0, help="force in N (total over the faces)")
    ap.add_argument("--material", default="Stahl S355", help="material name, see GET /v1/materials")
    ap.add_argument("--mesh", default="mittel", choices=["grob", "mittel", "fein", "sehr_fein"])
    ap.add_argument("--timeout", type=int, default=900, help="seconds to wait for the result")
    a = ap.parse_args()
    if not KEY.startswith("s4a_"):
        sys.exit("Set SIM4_KEY to your API key (s4a_...). Create one at https://sim4agent.com/account")

    s = call("GET", "/v1/status")
    print(f"compute node {s.get('compute_node')}, queue {s.get('queue')}")

    if a.file:
        with open(a.file, "rb") as f:
            m = call("POST", "/v1/models", raw=f.read(), filename=os.path.basename(a.file))
    else:
        m = call("POST", "/v1/models", body={"example": a.example})
    print(f"model {m['id']}: {m['status']}")
    t0 = time.time()
    while m["status"] not in ("ready", "failed", "needs_repair", "needs_service"):
        if time.time() - t0 > a.timeout:
            sys.exit(f"model still '{m['status']}' after {a.timeout} s - try again later: GET /v1/models/{m['id']}")
        time.sleep(3)
        m = call("GET", f"/v1/models/{m['id']}")
    if m["status"] != "ready":
        sys.exit(f"model {m['status']}: {json.dumps(m.get('repair') or m.get('error') or {}, ensure_ascii=False)}")

    if a.fixed and a.force:
        job = {"model_id": m["id"], "material": a.material, "mesh": a.mesh,
               "supports": [{"type": "fixed", "faces": [int(x) for x in a.fixed.split(",")]}],
               "loads": [{"type": "force", "faces": [int(x) for x in a.force.split(",")], "vector": [a.fx, a.fy, a.fz]}]}
    elif m.get("suggested_setup"):
        setup = {k: v for k, v in m["suggested_setup"].items() if k in JOB_FIELDS}  # drops notes etc.
        job = {"model_id": m["id"], "mesh": a.mesh, **setup}
    else:
        print("Faces of your part (id, type, area m², centroid m, normal):")
        for f in m.get("faces", [])[:40]:
            print(f"  {f['id']:>3} {f.get('type', ''):<9} {f.get('area_m2', 0):.3e} {f.get('centroid')} {f.get('normal')}")
        sys.exit("Pick faces and run again with --fixed <ids> --force <ids> --fz <N>.")
    job["intent"] = "Example script: does the part hold the load?"

    price = call("POST", "/v1/jobs?dry_run=1", body=job)
    print(f"cost {price['cost']} credits, balance {price.get('balance')}, enough: {price.get('enough')}")
    if not price.get("enough", True):
        sys.exit("Not enough credits - see https://sim4agent.com/pricing/")

    j = call("POST", "/v1/jobs", body=job)
    print(f"job {j['id']}: {j['status']}  (expected: {(j.get('eta') or {}).get('text', '-')})")
    t0 = time.time()
    while j["status"] in ("queued", "awaiting_approval", "running"):
        if time.time() - t0 > a.timeout:
            sys.exit(f"still '{j['status']}' after {a.timeout} s - the result link keeps working: {j.get('view_url')}")
        time.sleep(10)
        j = call("GET", f"/v1/jobs/{j['id']}")
    if j["status"] != "succeeded":
        e = j.get("error") or {}
        sys.exit(f"job {j['status']}: {e.get('message')} (error id {e.get('error_id')}); credits are refunded")
    r = j.get("result") or {}
    print(f"passed: {r.get('passed')}  min. safety factor: {r.get('min_safety_factor')}")
    print(f"max. von Mises stress: {r.get('max_von_mises_pa')} Pa  max. displacement: {r.get('max_displacement_m')} m")
    print(f"3D result (private, opens when signed in): {j.get('view_url')}")


if __name__ == "__main__":
    main()
