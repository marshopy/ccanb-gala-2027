"""Save the Grandpa walk-in shot as two drafts, Seedance 2.5 and 2.6 Flash, same prompt and pictures, true 1080p. Costs nothing.
usage: python3 save_walkin_test.py      then run_shots.py with the quoted prices"""
import json, os, re, subprocess
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
P = "b55be6d1-35c6-44c9-a9b8-ac34985423bb"
N = json.load(open(V + "nodes.json")); FACE, STAGE = N["GRANDPA_look2_gptimage2.6_t1"], N["STILL_set_seedream5.5_t2"]
def cli(*a):
    r = subprocess.run(["dreamina-canvas", *a, "--project-id", P, "--format", "json", "--non-interactive"], capture_output=True, text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok": False, "raw": (r.stdout + r.stderr)[:400]}
PROMPT = ("Night, on the stage of {{node:%s}}, with the same stone pillars, white silk ribbon, drums, low mist and pool of warm light. The elderly man from {{node:%s}} walks in slowly and calmly from the left and stops beside the large stone pillar on the left. "
          "Keep his face exactly as in the portrait: the same broad, full, softly rounded face, thick pure-white hair combed straight back, thin gold-metal rectangular glasses and sturdy build. He wears a long, ankle-length dark-indigo traditional Chinese robe with a mandarin collar and cloth knot buttons. "
          "Seen at three-quarter angle, he lifts his eyes toward a soft golden light high on the right, and a quiet, warm smile appears. The camera starts wide and moves slowly closer until he is framed from the waist up on the left side; the right half of the picture stays empty. "
          "He does not speak: his mouth stays gently closed the whole time. He never looks into the lens. Nobody else is in the picture. Photorealistic, cinematic, one continuous shot, no text, no music.") % (STAGE, FACE)
for title, model, old in (("GRANDPA_walkin_seedance2.5_t1", "seedance_2.5", N.get("GRANDPA_walkin_draft")), ("GRANDPA_walkin_seedance2.6flash_t1", "seedance_2.6_flash", None)):
    f = ["--title", title, "--mode", "m2v", "--model", model, "--ratio", "16:9", "--resolution", "1080p", "--duration", "7", "--count", "1", "--prompt", PROMPT, "--ref", "node:" + STAGE, "--ref", "node:" + FACE]
    node = N.get(title) or old
    c = cli("node", "edit", "video", "--node-id", node, *f) if node else cli("node", "create", "video", *f)
    if not c.get("ok"): print(title, "NOT SAVED", json.dumps(c.get("error", c))[:500]); continue
    node = node or re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c)).group(1)
    N[title] = node; N.pop("GRANDPA_walkin_draft", None); json.dump(N, open(V + "nodes.json", "w"), indent=1, ensure_ascii=False)
    q = cli("node", "quote", "--node-id", node); it = ((q.get("data") or {}).get("items") or [{}])[0]
    print(title, node, "saved, price", it.get("maxCredits"), it.get("error", ""), flush=True)
