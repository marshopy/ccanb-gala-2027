"""Save two Grandpa test drafts with the new portrait and quote them on Seedance 2.5 and 2.6 Flash. Costs nothing.
new  = a new walk-in shot from the empty stage and the portrait
swap = the existing S14 clip with the man replaced by the portrait
usage: python3 quote_grandpa.py"""
import json, os, re, subprocess
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
P = "b55be6d1-35c6-44c9-a9b8-ac34985423bb"
N = json.load(open(V + "nodes.json")); J = json.load(open(V + "jobs.json"))
FACE, STAGE = N["GRANDPA_look2_gptimage2.6_t1"], N["STILL_set_seedream5.5_t2"]
S14 = N.get("S14_seedance2.5_t1") or J["S14_seedance2.5_t1"]["nodeId"]
def cli(*a):
    r = subprocess.run(["dreamina-canvas", *a, "--project-id", P, "--format", "json", "--non-interactive"], capture_output=True, text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok": False, "raw": (r.stdout + r.stderr)[:400]}
MAN = ("the elderly man from {{node:%s}}: the same broad, full, softly rounded face, thick pure-white hair combed straight back, thin gold-metal rectangular glasses and sturdy build, "
       "in a long dark-indigo traditional Chinese robe with cloth knot buttons" % FACE)
QUIET = "He does not speak: his mouth stays gently closed the whole time. He never looks into the lens. Nobody else is in the picture. Photorealistic, cinematic, no text, no music."
PROMPT = {
    "GRANDPA_walkin": ("Wide shot on the night stage of {{node:%s}}, with the same stone pillars, white silk ribbon, drums, mist and pool of warm light. From the left, %s walks in slowly and calmly, seen from the side at three-quarter angle, "
                       "stops beside the large stone pillar on the left and lifts his eyes toward a soft golden light high on the right; a quiet, warm smile. The right half of the picture stays empty. The camera pushes in very slowly. " % (STAGE, MAN)) + QUIET,
    "GRANDPA_swap_S14": ("Keep the video {{node:%s}} exactly as it is: the same camera move, framing, stone pillars, golden light beams, mist, timing and gestures. Replace only the man with %s. " % (S14, MAN)) + QUIET,
}
REFS = {"GRANDPA_walkin": [FACE, STAGE], "GRANDPA_swap_S14": [S14, FACE]}
SECONDS = {"GRANDPA_walkin": 7, "GRANDPA_swap_S14": 12}
def flags(shot, model, res):
    f = ["--mode", "m2v", "--model", model, "--ratio", "16:9", "--resolution", res, "--duration", str(SECONDS[shot]), "--count", "1", "--prompt", PROMPT[shot]]
    for r in REFS[shot]: f += ["--ref", "node:" + r]
    return f
for shot in PROMPT:
    title = f"{shot}_draft"; node = N.get(title)
    for model, res in (("seedance_2.5", "1080p"), ("seedance_2.5", "720p"), ("seedance_2.6_flash", "720p"), ("seedance_2.6_flash", "1080p")):
        c = cli("node", "edit", "video", "--node-id", node, *flags(shot, model, res)) if node else cli("node", "create", "video", "--title", title, *flags(shot, model, res))
        if not node:
            g = re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c)); node = g and g.group(1)
            if node: N[title] = node; json.dump(N, open(V + "nodes.json", "w"), indent=1, ensure_ascii=False)
        if not c.get("ok"): print(shot, model, res, "NOT SAVED", json.dumps(c.get("error", c))[:500]); continue
        q = cli("node", "quote", "--node-id", node); it = ((q.get("data") or {}).get("items") or [{}])[0]; k = it.get("maxCredits")
        print(f"{shot}  {model}  {res}  {SECONDS[shot]} s  ->  {k} credits" + (f"  ({k / SECONDS[shot]:.1f} a second)" if k else "  " + json.dumps(q)[:400]), flush=True)
