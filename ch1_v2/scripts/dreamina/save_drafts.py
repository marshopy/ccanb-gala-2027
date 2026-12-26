"""Save the four Grandpa portraits and two 1080p stage tests as drafts and quote them (2026-12-24). Costs nothing."""
import json, os, subprocess, re, datetime
P="b55be6d1-35c6-44c9-a9b8-ac34985423bb"; R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + "/"
def cli(*a):
    r=subprocess.run(["dreamina-canvas",*a,"--project-id",P,"--format","json","--non-interactive"],capture_output=True,text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok":False,"raw":(r.stdout+r.stderr)[:400]}
LOOK=("Half-body studio portrait of a Chinese grandfather in his early nineties, with a sturdy build and broad shoulders. He has a broad, full, softly rounded face with wide cheeks, a wide soft jawline and a short neck; "
"healthy warm skin, smooth for his age, with gentle smile lines rather than deep wrinkles. Thick pure-white hair with volume, combed straight back from a high forehead. Sparse pale eyebrows and small, kind eyes with soft lids. "
"Thin gold-metal glasses with rectangular lenses. A calm, warm, closed-mouth smile. He wears a long dark-indigo traditional Chinese robe (changshan) with a mandarin collar and cloth knot buttons. "
"Front view, standing, arms relaxed at his sides, soft even studio light, plain light-grey background. Photorealistic, sharp, high detail, natural skin texture. No text, no logo.")
SET=("Slow, steady push-in across the empty stone-pillar plain at night exactly as in the first frame. Low mist drifts between the pillars, the long ribbon of white silk ripples gently like a sleeping river, moonlight shimmers softly. "
"Nobody is in the picture. Photorealistic, cinematic, no people, no text, no music.")
D=[("GRANDPA_look2_seedream5.5_t1","image",None,["--mode","t2i","--model","seedream_5.5","--ratio","3:4","--resolution","1.5K","--count","1","--prompt",LOOK]),
("GRANDPA_look2_gptimage2.6_t1","image",None,["--mode","t2i","--model","dreamina_gpt_image_2_6_sunburst","--ratio","3:4","--resolution","2K","--quality","high","--count","1","--prompt",LOOK]),
("GRANDPA_look2_nanobananapro_t1","image",None,["--mode","t2i","--model","gemini_3_image_pro","--ratio","3:4","--resolution","2K","--count","1","--prompt",LOOK]),
("GRANDPA_look2_nanobanana3_t1","image",None,["--mode","t2i","--model","jm_image_model_gg_bp_3","--ratio","3:4","--resolution","2K","--count","1","--prompt",LOOK]),
("SET_seedance2.6flash_t1","video","node_mnbv2grghq",["--mode","first_last_frame","--model","seedance_2.6_flash","--ratio","16:9","--resolution","1080p","--duration","5","--count","1","--prompt",SET,"--ref","node:node_g13g2r279h"]),
("SET_seedance1.0fast_t1","video",None,["--mode","first_last_frame","--model","seedance_pro_fast","--ratio","16:9","--resolution","1080p","--duration","5","--count","1","--prompt",SET,"--ref","node:node_g13g2r279h"])]
nodes=json.load(open(R+"ch1_v2/nodes.json")); ids=[]
for t,k,nid,f in D:
    c=cli("node","edit",k,"--node-id",nid,"--title",t,*f) if nid else cli("node","create",k,"--title",t,*f)
    g=nid or (re.search(r'"nodeId": ?"(node_\w+)"',json.dumps(c)) or [None,None])[1]
    print(t,g,"saved" if c.get("ok") else json.dumps(c)[:400],flush=True)
    if c.get("ok"): nodes[t]=g; ids.append((t,g))
json.dump(nodes,open(R+"ch1_v2/nodes.json","w"),indent=1,ensure_ascii=False)
q=cli("node","quote",*sum([["--node-id",g] for _,g in ids],[]))
price={i["nodeId"]:i.get("maxCredits") for i in (q.get("data") or {}).get("items",[])}
bal=json.loads(subprocess.run(["dreamina-canvas","auth","account"],capture_output=True,text=True).stdout)["data"]["availableCredits"]
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"); mod={t:f[3] for t,_,_,f in D}; res={t:f[7] for t,_,_,f in D}
with open(R+"runlog.md","a") as fh:
    for t,g in ids:
        print(t,"quote",price.get(g))
        fh.write(f"| {now} | v2 look2/1080p test | {t} | {mod[t]} | {'image' if 'GRANDPA' in t else '5 s req'} | {res[t]} | {g} | — | draft saved, not run (quote {price.get(g)}) | {bal} / {bal} | — |\n")
print("balance",bal, "" if q.get("ok") else json.dumps(q)[:400])
