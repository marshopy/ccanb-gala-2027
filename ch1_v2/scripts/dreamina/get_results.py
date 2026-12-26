"""Wait for the submitted jobs and download the results. Never overwrites a file. Costs nothing."""
import json, subprocess, re, os, datetime
from concurrent.futures import ThreadPoolExecutor
P="b55be6d1-35c6-44c9-a9b8-ac34985423bb"; R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + "/"
def cli(*a):
    r=subprocess.run(["dreamina-canvas",*a,"--project-id",P,"--format","json","--non-interactive"],capture_output=True,text=True)
    try: return json.loads(r.stdout or r.stderr)
    except Exception: return {"ok":False,"raw":(r.stdout+r.stderr)[:500]}
jobs=json.load(open(R+"ch1_v2/jobs.json")); T=[t for t in jobs if t.startswith(("GRANDPA_look2","SET_seedance"))]
def one(t):
    j=jobs[t]; w=cli("operation","wait",j["submitId"],"--timeout","8m"); s=json.dumps(w)
    img=t.startswith("GRANDPA"); out=("ch1_v2/looks/" if img else "ch1_v2/clips/")+t+(".png" if img else ".mp4")
    rid=re.search(r'"resourceId": ?"([^"]+)"',s); st=re.search(r'"(?:state|status)": ?"(\w+)"',s)
    if not (w.get("ok") and rid): return t,None,s[:700]
    if os.path.exists(R+out): return t,rid.group(1),"file exists, not overwritten"
    d=cli("resource","download",rid.group(1),"-o",R+out)
    return t,rid.group(1),(out if os.path.exists(R+out) else "DOWNLOAD ERR "+json.dumps(d)[:500])
with ThreadPoolExecutor(6) as ex:
    for t,rid,m in ex.map(one,T):
        done=rid and os.path.exists(R+m) if rid else False
        jobs[t].update(state="succeeded" if done else "check",resourceId=rid); 
        if done: jobs[t]["file"]=m
        print(t,rid,m,flush=True)
json.dump(jobs,open(R+"ch1_v2/jobs.json","w"),indent=1,ensure_ascii=False)
