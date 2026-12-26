"""Ask Dreamina for live prices of many video models, using one draft that is never run. Costs nothing."""
import json, subprocess, sys
P="b55be6d1-35c6-44c9-a9b8-ac34985423bb"; REF="node:node_g13g2r279h"
def cli(*a):
    r=subprocess.run(["dreamina-canvas",*a,"--project-id",P,"--format","json","--non-interactive"],capture_output=True,text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok":False,"raw":(r.stdout+r.stderr)[:300]}
PROMPT="PRICE CHECK ONLY, do not run. Slow push-in over the empty stone-pillar plain at night, mist drifting. No people."
def flags(m,mode,res,d):
    f=["--mode",mode,"--model",m,"--ratio","16:9","--resolution",res,"--duration",str(d),"--count","1","--prompt",PROMPT]
    return f+(["--ref",REF] if mode!="t2v" else [])
T=[("seedance_2.5","first_last_frame","720p",10),("seedance_2.5","first_last_frame","1080p",10),("seedance_2.5","t2v","1080p",10),("seedance_2.5","m2v","1080p",10),("seedance_2.5","first_last_frame","1080p",5),
("seedance_2.5_flash","first_last_frame","720p",10),("seedance_2.6","first_last_frame","720p",10),("seedance_2.6","first_last_frame","1080p",10),
("seedance_2.6_flash","first_last_frame","720p",10),("seedance_2.6_flash","first_last_frame","1080p",10),("seedance_2.6_flash","t2v","1080p",10),("seedance_2.6_flash","m2v","1080p",10),("seedance_2.6_flash","first_last_frame","1080p",5),
("seedance_2.0","first_last_frame","1080p",10),("seedance_2.0_fast","first_last_frame","720p",10),("seedance_2.0_mini","first_last_frame","720p",10),
("seedance_pro_fast","first_last_frame","1080p",10),("wan_3.0","first_last_frame","1080P",10),("dreamina_happywan","first_last_frame","1080P",10),
("happyhorse_1.1","first_last_frame","1080P",10),("ltx_2.5_fast","first_last_frame","1080P",10),("pixverse_v7","first_last_frame","1080P",10),
("grok_imagine_1.5_lite","first_last_frame","1080P",10),("veo_3.1_lite","first_last_frame","1080p",8),("luma_ray_3.2","first_last_frame","1080P",5)]
node=None
for m,mode,res,d in T:
    if node is None:
        c=cli("node","create","video","--title","PRICE_CHECK_do_not_run",*flags(m,mode,res,d))
        s=json.dumps(c); 
        import re
        g=re.search(r'"nodeId": ?"(node_\w+)"',s)
        if not g: print("create failed",s[:600]); sys.exit(1)
        node=g.group(1); print("draft",node)
    else:
        c=cli("node","edit","video","--node-id",node,*flags(m,mode,res,d))
    if not c.get("ok"): print(m,mode,res,d,"SAVE ERR",json.dumps(c.get("error",c))[:250]); continue
    q=cli("node","quote","--node-id",node)
    it=(q.get("data") or {}).get("items",[{}])[0]
    print(m,mode,res,f"{d}s","->",it.get("maxCredits"),{k:v for k,v in it.items() if k not in("nodeId","maxCredits","preflight")} if it.get("maxCredits") is None else "", "" if q.get("ok") else json.dumps(q)[:300],flush=True)
a=cli("auth","account") if False else subprocess.run(["dreamina-canvas","auth","account"],capture_output=True,text=True).stdout
print("balance",json.loads(a)["data"]["availableCredits"])
