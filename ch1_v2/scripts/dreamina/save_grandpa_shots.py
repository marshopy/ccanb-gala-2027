"""Save the four other Grandpa shots as Seedance 2.6 Flash drafts, true 1080p, and quote them. Costs nothing.
Uploads two reference pictures once: Grandpa from the approved walk-in (robe, light) and the stage with the Tianshan mountains.
usage: python3 save_grandpa_shots.py      then run_shots.py with the quoted prices"""
import json, os, re, subprocess, sys, time
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
P = "b55be6d1-35c6-44c9-a9b8-ac34985423bb"
N = json.load(open(V + "nodes.json"))
def cli(*a):
    r = subprocess.run(["dreamina-canvas", *a, "--project-id", P, "--format", "json", "--non-interactive"], capture_output=True, text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok": False, "raw": (r.stdout + r.stderr)[:400]}
def keep(title, node): N[title] = node; json.dump(N, open(V + "nodes.json", "w"), indent=1, ensure_ascii=False)
def picture(title, clip, at):
    if title in N: return N[title]
    f = f"{V}looks/{title}.png"
    if not os.path.exists(f): subprocess.run(["ffmpeg", "-v", "error", "-ss", str(at), "-i", V + clip, "-frames:v", "1", "-vf", "scale=1920:1080:flags=lanczos", f], check=True)
    u = cli("resource", "upload", "--file", f, "--name", title); rid = re.search(r'"resourceId": ?"([^"]+)"', json.dumps(u))
    if not rid: sys.exit(f"{title} upload failed: {json.dumps(u)[:500]}")
    c = cli("node", "create", "image", "--title", title, "--resource-id", rid.group(1), "--import-kind", "local_upload"); g = re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c))
    if not (c.get("ok") and g): sys.exit(f"{title} node failed: {json.dumps(c)[:500]}")
    keep(title, g.group(1)); print(title, g.group(1), "uploaded", flush=True); return g.group(1)
HIM = picture("REF_grandpa_on_stage", "clips/GRANDPA_walkin_seedance2.6flash_t1.mp4", 6.9)
FAR = picture("REF_stage_tianshan", "edit_test/clean/S18_clean720.mkv", 4.9)
FACE, STAGE, KIZIL = N["GRANDPA_look2_gptimage2.6_t1"], N["STILL_set_seedream5.5_t2"], "node_gx5ztq3azr"
n = lambda x: "{{node:%s}}" % x
MAN = (f"the elderly man from {n(FACE)}, looking exactly as he does on the stage in {n(HIM)}: the same broad, full, softly rounded face, thick pure-white hair combed straight back, thin gold-metal rectangular glasses, sturdy build, "
       "and the same long, ankle-length dark-indigo traditional Chinese robe with cloth knot buttons and narrow white cuffs")
QUIET = "He does not speak: his mouth stays gently closed the whole time. He never looks into the lens. He is the only person in the picture; nobody else ever appears. Photorealistic, cinematic, one continuous shot, natural skin texture, no lamps or lanterns, no text, no music."
SHOTS = {
    "lookup": (12, [FACE, HIM, STAGE], f"Medium close-up at night on the stage of {n(STAGE)}, beside the large stone pillar. On the left half of the picture stands {MAN}. At first he keeps looking up in quiet wonder at a soft golden light high on the right, "
               "and warm gold moves gently over his face. Then he lifts one hand and slowly draws a single brush stroke in the air, as if writing. Finally he lowers his hand and his eyes, looks down toward the lower right, past the edge of the picture, and nods gently with a kind smile. Very slow push-in. The right side of the picture stays empty, with soft mist and dim pillars out of focus. "),
    "smile": (10, [FACE, HIM, STAGE], f"Close-up at night on the stage of {n(STAGE)}, in front of a weathered stone pillar, softly lit in warm gold. On the left half of the picture is {MAN}, at three-quarter angle. He looks down toward the lower right, past the edge of the picture, listening with kind attention. "
              "Then a warm, proud smile slowly spreads over his face, his eyes crinkle, and he gives one slow nod. He keeps smiling. The camera is still. Behind him, dark blue night, low mist and dim drums, softly out of focus. "),
    "rivers": (13, [FACE, HIM, FAR], f"Wide shot at night on the stage of {n(FAR)}, with the same stone pillars, white silk ribbon, pool of warm light and the snow-capped mountains far behind. On the left third of the picture stands {MAN}, seen from behind at three-quarter angle, his face in profile toward the mountains. "
               "He slowly raises his arm, and his open hand follows the white silk ribbon from the ground toward the far mountains, as if showing the way along a river. He holds it there for a moment, lowers his arm, and turns his head toward the lower right, past the edge of the picture, with a gentle smile. The silk ripples like flowing water, thin mist drifts, small golden glints run along the silk. The camera drifts forward very slowly. "),
    "walkaway": (5, [FACE, HIM, STAGE, KIZIL], f"Wide shot from behind at night on the stage of {n(STAGE)}, with the same stone pillars, white silk ribbon, drums and pool of warm light. {MAN[0].upper() + MAN[1:]}, seen only from the back, walks slowly and steadily away from the camera, along the white silk ribbon between the stone pillars. "
                 f"Far ahead in the mist appears the cliff of {n(KIZIL)}, its cave mouths glowing warm gold under the night sky. The camera is still. "),
}
for name, (sec, refs, text) in SHOTS.items():
    title = f"GRANDPA_{name}_seedance2.6flash_t1"
    f = ["--title", title, "--mode", "m2v", "--model", "seedance_2.6_flash", "--ratio", "16:9", "--resolution", "1080p", "--duration", str(sec), "--count", "1", "--prompt", text + QUIET]
    for r in refs: f += ["--ref", "node:" + r]
    c = cli("node", "edit", "video", "--node-id", N[title], *f) if title in N else cli("node", "create", "video", *f)
    if not c.get("ok"): print(title, "NOT SAVED", json.dumps(c.get("error", c))[:500]); continue
    if title not in N: keep(title, re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c)).group(1))
    for _ in range(6):  # the price request sometimes fails for a moment
        k = (((cli("node", "quote", "--node-id", N[title]).get("data") or {}).get("items") or [{}])[0]).get("maxCredits")
        if k is not None: break
        time.sleep(5)
    print(title, N[title], f"{sec} s, price {k}", flush=True)
