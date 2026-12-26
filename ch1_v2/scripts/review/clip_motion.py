"""Compare movement and sharpness of the two 1080p stage tests."""
import os, subprocess
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+"/clips/"
def m(x):
    f=D+f"SET_seedance{x}_t1.mp4"
    def g(vf):
        r=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-vf",vf+",metadata=print:file=-","-f","null","-"],capture_output=True,text=True).stdout
        return [float(l.split("=")[1]) for l in r.splitlines() if "YAVG" in l or "blur=" in l]
    d=g("scale=1920:1080,tblend=all_mode=difference,signalstats"); d=d[::1]
    b=g("scale=1920:1080,blurdetect")
    return x,len(d),"frame change avg %.2f max %.2f"%(sum(d)/len(d),max(d)),"near-still frames",sum(v<0.02 for v in d),"blur (lower=sharper) %.2f"%(sum(b)/max(1,len(b)))
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(m,("1.0fast","2.6flash")): print(*r)
