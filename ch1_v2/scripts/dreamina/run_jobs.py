"""SPENDS CREDITS. Run the saved drafts one by one, with a credit limit each, and stop if a charge is not as quoted.
Ask the user first. Jobs already in jobs.json are skipped."""
import json, subprocess, uuid, datetime, re, sys, os
from concurrent.futures import ThreadPoolExecutor
P="b55be6d1-35c6-44c9-a9b8-ac34985423bb"; R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + "/"
def raw(*a,t=150):
    r=subprocess.run(["dreamina-canvas",*a,"--format","json","--non-interactive"],capture_output=True,text=True,timeout=t)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok":False,"raw":(r.stdout+r.stderr)[:500]}
cli=lambda *a,**k: raw(*a,"--project-id",P,**k)
bal=lambda: int(raw("auth","account")["data"]["availableCredits"])
N=json.load(open(R+"ch1_v2/nodes.json"))
J=[("GRANDPA_look2_seedream5.5_t1",8),("GRANDPA_look2_gptimage2.6_t1",42),("GRANDPA_look2_nanobananapro_t1",53),("GRANDPA_look2_nanobanana3_t1",23),("SET_seedance1.0fast_t1",45),("SET_seedance2.6flash_t1",200)]
jobs=json.load(open(R+"ch1_v2/jobs.json")); b=bal(); print("start balance",b,flush=True)
for t,cap in J:
    if t in jobs: print(t,"already submitted, skipping"); continue
    n=N[t]; c=cli("node","confirm","--node-id",n,"--credit-ceiling",str(cap))
    tok=re.search(r'"creditConfirmationToken": ?"([^"]+)"',json.dumps(c)); sid=str(uuid.uuid4())
    jobs[t]={"nodeId":n,"submitId":sid,"state":"submitting"}; json.dump(jobs,open(R+"ch1_v2/jobs.json","w"),indent=1,ensure_ascii=False)
    r=cli("node","run","--node-id",n,"--submit-id",sid,*(["--credit-token",tok.group(1)] if tok else []))
    a=bal(); spent=b-a; ok=r.get("ok")
    jobs[t].update(state="submitted" if ok else "error",credits=spent,before=b,after=a)
    json.dump(jobs,open(R+"ch1_v2/jobs.json","w"),indent=1,ensure_ascii=False)
    print(t,"ok" if ok else "ERR "+json.dumps(r.get("error",r))[:400],"charged",spent,"balance",a,flush=True); b=a
    if spent>cap or not ok: print("STOP: charge or submission not as expected"); break
