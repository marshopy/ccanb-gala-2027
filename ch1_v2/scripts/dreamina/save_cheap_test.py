"""Save two 5-second test clips on the cheapest 1080p model (Seedance 1.0 Fast) as drafts, and quote them (2026-12-25). Costs nothing.
Question to answer: is it good enough for the calm backgrounds of Chapters 2 to 4, at 9 credits a second instead of 40?
usage: python3 save_cheap_test.py"""
import json, os, re, subprocess
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
ROOT = os.path.dirname(V[:-1]) + "/"
P = "b55be6d1-35c6-44c9-a9b8-ac34985423bb"
N = json.load(open(V + "nodes.json"))
def cli(*a):
    r = subprocess.run(["dreamina-canvas", *a, "--project-id", P, "--format", "json", "--non-interactive"], capture_output=True, text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok": False, "raw": (r.stdout + r.stderr)[:400]}
def keep(t, g): N[t] = g; json.dump(N, open(V + "nodes.json", "w"), indent=1, ensure_ascii=False)
find = lambda key, d: (re.search(rf'"{key}": ?"([^"]+)"', json.dumps(d)) or [None, None])[1]
LAMPS = "CH4_audience_seedream5.5_t3_fixed"
if LAMPS not in N:  # repaired on the Mac, so it has to be uploaded once
    rid = find("resourceId", cli("resource", "upload", "--file", f"{ROOT}ch4/stills/{LAMPS}.png", "--name", LAMPS))
    keep(LAMPS, find("nodeId", cli("node", "create", "image", "--title", LAMPS, "--resource-id", rid, "--import-kind", "local_upload")))
END = " The camera stays still. Everything keeps its shape and place. One continuous shot, no cut. No people, no text, no music."
SHOTS = {
    "CH2_river_seedance1.0fast_t1": ("CH2_river_seedream5.5_t1", "The little river flows gently toward the camera with small soft ripples, the reflections shimmer, thin mist drifts slowly under the stone bridge, the willow branches and reeds sway lightly in a soft breeze." + END),
    "CH4_audience_seedance1.0fast_t1": (LAMPS, "The red and gold lanterns sway very gently in a light breeze, their warm light glows and pulses softly, the tassels swing a little, the paper-cut garlands tremble slightly." + END)}
def quote(g):
    q = cli("node", "quote", "--node-id", g); return ((q.get("data") or {}).get("items") or [{}])[0].get("maxCredits")
def flags(model, res, sec, text, ref): return ["--mode", "first_last_frame", "--model", model, "--ratio", "16:9", "--resolution", res, "--duration", str(sec), "--count", "1", "--prompt", text, "--ref", "node:" + N[ref]]
for t, (ref, text) in SHOTS.items():
    if t not in N:
        c = cli("node", "create", "video", "--title", t, *flags("seedance_2.6_flash", "720p", 6, text, ref)); g = find("nodeId", c)
        if not (c.get("ok") and g): print("SAVE ERROR", t, json.dumps(c)[:500]); continue
        keep(t, g); print(t, g)
    if t.startswith("CH2"):  # other ways to spend the same credits, prices only
        for m, r, s in [("seedance_2.6_flash", "720p", 6), ("seedance_2.6_flash", "1080p", 4), ("seedance_pro_fast", "1080p", 10)]:
            c = cli("node", "edit", "video", "--node-id", N[t], *flags(m, r, s, text, ref)); print("  price only:", m, r, f"{s} s ->", quote(N[t]) if c.get("ok") else json.dumps(c)[:200])
    c = cli("node", "edit", "video", "--node-id", N[t], *flags("seedance_pro_fast", "1080p", 5, text, ref))
    print(t, "seedance_pro_fast 1080p 5 s ->", quote(N[t]) if c.get("ok") else json.dumps(c)[:300])
print("balance", cli("auth", "account").get("data", {}).get("availableCredits") or json.loads(subprocess.run(["dreamina-canvas", "auth", "account", "--format", "json"], capture_output=True, text=True).stdout)["data"]["availableCredits"])
