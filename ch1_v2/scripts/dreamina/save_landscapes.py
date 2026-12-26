"""Save landscapes as Seedance 2.6 Flash drafts, true 1080p, and quote them. Costs nothing.
S08, S09 and S21 start from the 1080p location pictures; the others follow frames of the old 720p clips as references.
usage: python3 save_landscapes.py S01 S02 ...      then run_shots.py with the quoted prices"""
import json, os, re, subprocess, sys, time
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
P = "b55be6d1-35c6-44c9-a9b8-ac34985423bb"
N = json.load(open(V + "nodes.json"))
def cli(*a):
    r = subprocess.run(["dreamina-canvas", *a, "--project-id", P, "--format", "json", "--non-interactive"], capture_output=True, text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok": False, "raw": (r.stdout + r.stderr)[:400]}
def keep(title, node): N[title] = node; json.dump(N, open(V + "nodes.json", "w"), indent=1, ensure_ascii=False)
def picture(title, clip, at, fx="null"):
    if title in N: return N[title]
    f = f"{V}looks/{title}.png"
    if not os.path.exists(f): subprocess.run(["ffmpeg", "-v", "error", "-ss", str(at), "-i", V + clip, "-frames:v", "1", "-vf", fx + ",scale=1920:1080:flags=lanczos", f], check=True)
    u = cli("resource", "upload", "--file", f, "--name", title); rid = re.search(r'"resourceId": ?"([^"]+)"', json.dumps(u))
    if not rid: sys.exit(f"{title} upload failed: {json.dumps(u)[:500]}")
    c = cli("node", "create", "image", "--title", title, "--resource-id", rid.group(1), "--import-kind", "local_upload"); g = re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c))
    if not (c.get("ok") and g): sys.exit(f"{title} node failed: {json.dumps(c)[:500]}")
    keep(title, g.group(1)); return g.group(1)
PEAKS = picture("REF_snow_peaks", "clips/S07_seedance2.5_t1.mp4", 0.6)
ICE = picture("REF_melting_ice", "clips/S07_seedance2.5_t1.mp4", 3.5)
FLIGHT = picture("REF_final_flight", "clips/S23_seedance2.5_t3.mp4", 3.0)
NOGREEN = "huesaturation=colors=c+g:hue=25:saturation=-0.7:intensity=-0.5:strength=4"
EARTH = picture("REF_cracked_earth", "clips/S01_seedance2.5_t1.mp4", 1.5)
RING = picture("REF_silver_ring", "clips/S02_seedance2.5_t1.mp4", 1.6)
RIDGES = picture("REF_silver_mountains", "clips/S02_seedance2.5_t1.mp4", 7.0, NOGREEN)
DRUMS = picture("REF_drum_mountains", "clips/S06_seedance2.5_t1.mp4", 1.4)
GOLD = picture("REF_golden_river", "clips/S12_seedance2.5_t3.mp4", 0.3)
RIVER, GORGE, KIZIL = (N[f"STILL_{k}_seedream5.5_t1"] for k in ("yellow_river", "kuimen", "kizil"))
n = lambda x: "{{node:%s}}" % x
END = " Photorealistic, cinematic, natural fine detail, sharp from front to back. No people, no vehicles, no modern buildings, no music, no text."
SAME = " Exactly the place in the first frame from beginning to end; the land keeps its shape. One continuous shot, no cut, no dissolve."
SHOTS = {
    "S07": (6, "m2v", [PEAKS, ICE], f"Two shots. First three seconds: majestic snow-covered peaks in western China at first light, exactly the view in {n(PEAKS)}, the ridges glowing pale gold, the valleys in deep blue shadow; the camera glides forward very slowly. "
            f"Then one clean cut. Last three seconds: a close view of melting ice, as in {n(ICE)}: a thick, clear edge of ice with small icicles over dark wet rock, bright drops swelling and falling one after another, thin trickles of meltwater running over the rock; the camera drifts slowly sideways."),
    "S08": (7, "first_last_frame", [RIVER], "High aerial shot. The camera glides forward slowly and evenly toward the great horseshoe bend of the Yellow River, brown with silt, flowing visibly around the terraced headland, with the dry, layered Loess Plateau to the horizon under hazy late-afternoon sun. The whole bend stays in view." + SAME),
    "S09": (5, "first_last_frame", [GORGE], "Aerial shot at dawn over the Yangtze at the entrance to Qutang Gorge. The camera glides forward slowly and majestically above the wide grey-green river toward the gap between the pale-topped peak and the sheer limestone cliff. White mist drifts low over the water, the river ripples gently, the small wooden boat moves slowly. Calm and painterly." + SAME),
    "S21": (6, "first_last_frame", [KIZIL], "Slow, steady aerial push-in at dusk toward the ancient cave cliff, sandstone gold against a deep blue sky. The soft warm light inside the cave mouths flickers very gently, the poplars at the foot of the cliff stir in a light wind, the snow peaks stand still far behind. Ancient, quiet, majestic." + SAME),
    "S23": (8, "m2v", [GORGE, FLIGHT], f"Grand night flight, fast and powerful. The camera flies low over the Yangtze straight toward the entrance to Qutang Gorge, the place in {n(GORGE)}, its two huge cliffs standing like an open gate. The light and colours are those of {n(FLIGHT)}: the left cliff glows strong red, the right cliff glows rich gold, the sky and mist are vivid deep blue, and the colours pulse brighter as if with drumbeats. "
            "The river has become a giant ribbon of white silk, surging and billowing through the gate, its folds clearly visible. Bright, saturated, high contrast, triumphant. The rock of the cliffs stays crisp and detailed. The camera rushes through the gate, and in the last second everything beyond it falls into darkness. One continuous shot. No fire, no lava, no boats."),
    "S01": (4, "m2v", [EARTH], f"Extreme close-up in total darkness, slow motion. One real drop of water, soft, clear and slightly wobbling, not a glass ball, falls slowly and steadily straight down through the black void, catching a faint glint of light. Below it the dry, cracked, barren earth of {n(EARTH)} slowly comes into view out of the dark. "
            "At about three seconds the drop touches the earth, breaks softly, and one ring of silver light ripples outward. The camera follows the drop gently. One continuous shot, no cut."),
    "S02": (8, "m2v", [RING, RIDGES], f"High view looking down on a dark, barren plain at night, slowly rising and tilting up. First a small point of soft silver light, then one glowing ring of light spreads outward across the ground, as in {n(RING)}, and more rings follow. As they spread, the rings rise from the ground and become the glowing silver outlines of mountain ranges, as in {n(RIDGES)}, under a plain deep-blue night sky. "
            "Mysterious, ancient, poetic. Only silver, black and deep blue; no green, no northern lights, no moon. One continuous shot with a slow, even camera rise, no cut."),
    "S06": (7, "m2v", [DRUMS], f"Wide shot at night, exactly the view in {n(DRUMS)}: a low, dark mountain range far across a misty plain. The mountains glow from inside like a slow heartbeat. At the start they are dark. At about one second a warm amber glow swells along the ridges and fades away again. They stay dark. At about five seconds the amber glow swells a second time, stronger, and slowly fades. "
            "With each glow, a low wave of mist rolls outward across the ground. Very slow push-in. No fire, no lava, no smoke. One continuous shot, no cut."),
    "S12": (6, "m2v", [GOLD, RIVER], f"High aerial view at night over the great horseshoe bend of the Yellow River, the place in {n(RIVER)}, in the light and colours of {n(GOLD)}. The land is dark blue and quiet; only the river shines, one broad, smooth band of liquid gold, clearly water, rippling and flowing. "
            "Then golden light slowly lifts off the water as a few long, soft, wide ribbons, like strokes of a wet brush or floating silk, drifting upward and thinning out, while the land fades into near-black blue and the centre of the picture becomes calm and dark. The ribbons are smooth and rounded; no flames, no fire, no sparks, no lightning, no trees, no roots, no writing, no symbols. Slow, even camera rise. One continuous shot, no cut."),
}
for s in sys.argv[1:]:
    sec, mode, refs, text = SHOTS[s]
    title = f"{s}_seedance2.6flash_t1"
    f = ["--title", title, "--mode", mode, "--model", "seedance_2.6_flash", "--ratio", "16:9", "--resolution", "1080p", "--duration", str(sec), "--count", "1", "--prompt", text + END]
    for r in refs: f += ["--ref", "node:" + r]
    c = cli("node", "edit", "video", "--node-id", N[title], *f) if title in N else cli("node", "create", "video", *f)
    if not c.get("ok"): print(title, "NOT SAVED", json.dumps(c.get("error", c))[:500]); continue
    if title not in N: keep(title, re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c)).group(1))
    for _ in range(6):  # the price request sometimes fails for a moment
        k = (((cli("node", "quote", "--node-id", N[title]).get("data") or {}).get("items") or [{}])[0]).get("maxCredits")
        if k is not None: break
        time.sleep(5)
    print(title, N[title], f"{sec} s, price {k}", flush=True)
