"""Save two 720p test clips for the free daily credits as drafts, and quote them (2026-12-29). Costs nothing.
Questions to answer: do Grandpa's lips follow a voice recording, and is 720p, enlarged on the Mac, good enough for the calm backgrounds?
The voice is the AI narrator of Chapter 1, not a real person.
usage: python3 save_free_test.py      then run_shots.py with the quoted prices"""
import json, os, re, subprocess
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
P = "b55be6d1-35c6-44c9-a9b8-ac34985423bb"
N = json.load(open(V + "nodes.json")); A = json.load(open(V + "audio_nodes.json"))
def cli(*a):
    r = subprocess.run(["dreamina-canvas", *a, "--project-id", P, "--format", "json", "--non-interactive"], capture_output=True, text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok": False, "raw": (r.stdout + r.stderr)[:400]}
n = lambda x: "{{node:%s}}" % x
FACE, HIM, SET, LINE, STREET = N["GRANDPA_look2_gptimage2.6_t1"], N["REF_grandpa_on_stage"], N["CH4_envelope_seedream5.5_t2"], A["S21_narration_t1"], N["CH2_street_seedream5.5_t1"]
LIPS = (f"Medium close-up, warm red and gold festive light. In front of the softly blurred background of {n(SET)} stands the elderly man from {n(FACE)}, looking exactly as he does in {n(HIM)}: the same broad, full, softly rounded face, thick pure-white hair combed straight back, "
        "thin gold-metal rectangular glasses, sturdy build, and the same dark-indigo traditional Chinese robe with cloth knot buttons. His face is turned almost fully to the camera, his mouth is clearly visible and never covered, and he looks slightly past the camera to the lower right, warm and kind. "
        f"He speaks the recording {n(LINE)} exactly as it is, with the same voice, words and timing: \"The Kizil Caves, beneath the Tianshan Mountains.\" His lips, jaw and cheeks match every word of the recording. When the recording ends he closes his mouth and smiles gently. "
        "The camera is still. He is the only person in the picture. Photorealistic, cinematic, one continuous shot, natural skin texture, no text, no music.")
SNOW = ("Light snow falls slowly and evenly over the quiet street at dusk, small soft flakes, no wind. The warm light in the windows and porches glows and flickers very faintly. "
        "The camera stays still. Everything keeps its shape and place. One continuous shot, no cut. No people, no moving cars, no text, no music.")
SHOTS = {"CH4_grandpalips_seedance2.6flash720p_t1": ("m2v", "seedance_2.6_flash", 5, LIPS, [FACE, HIM, SET, LINE]),
         "CH2_street_seedance1.0fast720p_t1": ("first_last_frame", "seedance_pro_fast", 10, SNOW, [STREET])}
for t, (mode, model, sec, text, refs) in SHOTS.items():
    f = ["--title", t, "--mode", mode, "--model", model, "--ratio", "16:9", "--resolution", "720p", "--duration", str(sec), "--count", "1", "--prompt", text]
    for r in refs: f += ["--ref", "node:" + r]
    c = cli("node", "edit", "video", "--node-id", N[t], *f) if t in N else cli("node", "create", "video", *f)
    if not c.get("ok"): print(t, "NOT SAVED", json.dumps(c.get("error", c))[:600]); continue
    if t not in N: N[t] = re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c)).group(1); json.dump(N, open(V + "nodes.json", "w"), indent=1, ensure_ascii=False)
    q = cli("node", "quote", "--node-id", N[t]); i = ((q.get("data") or {}).get("items") or [{}])[0]
    print(t, N[t], f"{sec} s, price", i.get("maxCredits") or json.dumps(q)[:500], flush=True)
