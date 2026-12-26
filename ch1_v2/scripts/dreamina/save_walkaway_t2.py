"""Save take 2 of the walking-away shot as a draft and quote it. Costs nothing.
Take 1 had two places as references (stage and Kizil cliff) and melted one into the other. Take 2 starts from take 1's first frame,
which is right, and the cliff is only described in words. usage: python3 save_walkaway_t2.py"""
import json, os, re, subprocess, sys, time
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
P = "b55be6d1-35c6-44c9-a9b8-ac34985423bb"; N = json.load(open(V + "nodes.json"))
def cli(*a):
    r = subprocess.run(["dreamina-canvas", *a, "--project-id", P, "--format", "json", "--non-interactive"], capture_output=True, text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok": False, "raw": (r.stdout + r.stderr)[:400]}
def keep(t, n): N[t] = n; json.dump(N, open(V + "nodes.json", "w"), indent=1, ensure_ascii=False)
PIC, SHOT = "REF_walkaway_first_frame", "GRANDPA_walkaway_seedance2.6flash_t2"
if PIC not in N:
    f = f"{V}looks/{PIC}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-i", V + "clips/GRANDPA_walkaway_seedance2.6flash_t1.mp4", "-frames:v", "1", "-pix_fmt", "rgb24", f], check=True)
    rid = re.search(r'"resourceId": ?"([^"]+)"', json.dumps(cli("resource", "upload", "--file", f, "--name", PIC)))
    if not rid: sys.exit("upload failed")
    c = cli("node", "create", "image", "--title", PIC, "--resource-id", rid.group(1), "--import-kind", "local_upload"); keep(PIC, re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c)).group(1))
PROMPT = ("Wide shot from behind, exactly the same place as in the first frame from beginning to end: the stone pillars, the white silk ribbon, the drums, the bare ground and the pool of warm light never move and never change. "
          "The elderly man in the long dark-indigo robe, seen only from the back, walks slowly and steadily away from the camera along the silk ribbon, between the stone pillars and on into the mist, his feet always on the ground, slowly growing smaller. "
          "Very far away, behind the pillars, a few small warm golden lights of cave mouths begin to glow faintly in a dark, distant cliff, half hidden by the mist and the night. The camera is completely still. "
          "He never turns around. Nobody else is in the picture. Photorealistic, cinematic, one continuous shot, no cut, no dissolve, no change of place, no lamps or lanterns, no text, no music.")
f = ["--title", SHOT, "--mode", "first_last_frame", "--model", "seedance_2.6_flash", "--ratio", "16:9", "--resolution", "1080p", "--duration", "5", "--count", "1", "--prompt", PROMPT, "--ref", "node:" + N[PIC]]
c = cli("node", "edit", "video", "--node-id", N[SHOT], *f) if SHOT in N else cli("node", "create", "video", *f)
if not c.get("ok"): sys.exit("not saved: " + json.dumps(c.get("error", c))[:500])
if SHOT not in N: keep(SHOT, re.search(r'"nodeId": ?"(node_\w+)"', json.dumps(c)).group(1))
for _ in range(6):
    k = (((cli("node", "quote", "--node-id", N[SHOT]).get("data") or {}).get("items") or [{}])[0]).get("maxCredits")
    if k is not None: break
    time.sleep(5)
print(SHOT, N[SHOT], "5 s, price", k)
