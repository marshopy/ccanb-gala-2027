"""SPENDS CREDITS. Run saved video drafts one at a time, each with a credit limit, then download the results to clips/. Ask the user first.
Stops if a price or a charge is not as expected. Skips jobs already in jobs.json (it only waits for them), never overwrites a file, never retries.
usage: python3 run_shots.py TITLE=LIMIT [TITLE=LIMIT ...]
On your own Dreamina account, first run: export DREAMINA_CANVAS=<your canvas ID>"""
import datetime, json, os, re, subprocess, sys, time, uuid
from concurrent.futures import ThreadPoolExecutor
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
P = os.environ.get("DREAMINA_CANVAS", "b55be6d1-35c6-44c9-a9b8-ac34985423bb"); CHAPTER = os.path.basename(V[:-1])
def raw(*a):
    r = subprocess.run(["dreamina-canvas", *a, "--format", "json", "--non-interactive"], capture_output=True, text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok": False, "raw": (r.stdout + r.stderr)[:500]}
cli = lambda *a: raw(*a, "--project-id", P)
balance = lambda: int(raw("auth", "account")["data"]["availableCredits"])
nodes = json.load(open(V + "nodes.json")); jobs = json.load(open(V + "jobs.json")); todo = [a.rsplit("=", 1) for a in sys.argv[1:]]
save = lambda: json.dump(jobs, open(V + "jobs.json", "w"), indent=1, ensure_ascii=False)
b = balance(); print("start balance", b, flush=True)
for t, cap in todo:
    cap = int(cap); n = nodes[t]
    old = jobs.get(t); sid = str(uuid.uuid4())
    if old and not (old.get("state") == "error" and old.get("credits") == 0): print(t, "already submitted, not run again"); continue
    if old:  # refused earlier: go on only if Dreamina has no record of it and the shot is still empty; keep the same request ID
        sid = old["submitId"]; st = cli("operation", "status", sid); shown = json.dumps(cli("node", "show", "--node-id", n))
        if st.get("ok") or (st.get("error") or {}).get("code") != 40012 or '"status": "empty"' not in shown: print("STOP:", t, "earlier request is unclear:", json.dumps(st)[:300]); break
        print(t, "earlier request never ran, sending it again with the same ID", flush=True)
    for _ in range(6):  # the price request sometimes fails for a moment; asking again is free
        k = (((cli("node", "quote", "--node-id", n).get("data") or {}).get("items") or [{}])[0]).get("maxCredits")
        if k is not None: break
        time.sleep(6)
    if k is None or k > cap: print("STOP:", t, "price is", k, "limit", cap); break
    c = cli("node", "confirm", "--node-id", n, "--credit-ceiling", str(cap)); tok = re.search(r'"creditConfirmationToken": ?"([^"]+)"', json.dumps(c))
    jobs[t] = {"nodeId": n, "submitId": sid, "state": "submitting"}; save()
    r = cli("node", "run", "--node-id", n, "--submit-id", sid, *(["--credit-token", tok.group(1)] if tok else []))
    a = balance(); jobs[t].update(state="submitted" if r.get("ok") else "error", credits=b - a, before=b, after=a); save()
    print(t, "submitted" if r.get("ok") else "ERROR " + json.dumps(r.get("error", r))[:500], "charged", b - a, "balance", a, flush=True)
    if b - a > cap or not r.get("ok"): print("STOP: not as expected"); break
    b = a
    if t != todo[-1][0]: time.sleep(50)  # a new request right after another one can clash with it
def fetch(t):
    j = jobs[t]; out = "clips/" + t + ".mp4"
    if os.path.exists(V + out): return t, "file exists, kept", out
    w = cli("operation", "wait", j["submitId"], "--timeout", "15m"); s = json.dumps(w); rid = re.search(r'"resourceId": ?"([^"]+)"', s)
    if not (w.get("ok") and rid): return t, "NOT FINISHED " + s[:700], None
    j["resourceId"] = rid.group(1); d = cli("resource", "download", rid.group(1), "-o", V + out)
    return (t, "downloaded", out) if os.path.exists(V + out) else (t, "DOWNLOAD ERROR " + json.dumps(d)[:400], None)
with ThreadPoolExecutor(4) as ex: done = list(ex.map(fetch, [t for t, _ in todo if jobs.get(t, {}).get("state") in ("submitted", "succeeded", "check")]))
with open(V + "../runlog.md", "a") as log:
    for t, msg, out in done:
        j = jobs[t]; j["state"] = "succeeded" if out else "check"
        if out: j["file"] = CHAPTER + "/" + out
        log.write(f"| {datetime.datetime.now():%Y-%m-%d %H:%M} | {CHAPTER} 1080p shots | {t} | {t.split('_')[-2]} | see clip | 1080p | {j['nodeId']} | {j['submitId']} | {j['state']}, charged {j.get('credits')} | {j.get('before')} / {j.get('after')} | {j.get('file', '—')} |\n"); print(t, msg, out or "", flush=True)
save(); print("end balance", balance())
