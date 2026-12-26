"""S18, step 2: take the girl out and carry the mountains behind the lantern forward.
usage: s18_fill.py <clips folder> <work folder>   ->  <work folder>/clean720.mkv"""
import cv2, numpy as np, sys, subprocess
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from common import load
from concurrent.futures import ThreadPoolExecutor
import s18_base as f0
from s18_base import B,N,G,ref,T,K,W,H,bl,rough,norm
O=sys.argv[2]; cv2.setNumThreads(2); w8,h8=160,90
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def spread(v,w):
    """v known where w>0 (small grid); fill the hole smoothly from its rim"""
    w=np.maximum(w,0)[...,None]; n=bl((v*w).astype(np.float32),2.0).reshape(v.shape); d=bl(w.astype(np.float32),2.0).reshape(w.shape)
    known=(d>.12); x=np.where(known,n/np.maximum(d,1e-3),0)
    y=x.copy(); c=known.astype(np.float32); 
    for s in (3,6,12,25,50):                                  # first guess, near to far
        nn=bl((x*known).astype(np.float32),s).reshape(v.shape); dd=bl(c,s).reshape(w.shape); y=np.where((~known)&(dd>.02)&(np.abs(y).sum(2,keepdims=True)==0),nn/np.maximum(dd,1e-3),y)
    ker=np.float32([[0,1,0],[1,0,1],[0,1,0]])/4
    for _ in range(500): y=np.where(known,x,cv2.filter2D(y.astype(np.float32),-1,ker,borderType=cv2.BORDER_REPLICATE).reshape(v.shape))
    return y.astype(np.float32)
small=lambda a:cv2.resize(a.astype(np.float32),(w8,h8),interpolation=cv2.INTER_AREA).reshape(h8,w8,-1)
big=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
def warp0(i): return cv2.warpAffine(ref,np.linalg.inv(G[i])[:2],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
sky=lambda i:max(T[max(i,K)-K][1,1]*262+T[max(i,K)-K][1,2],0)
def flowfield(i,hole,start=None):
    a=norm(B[i]); h=hole>0; src=warp0(i); tot=np.zeros((h8,w8,2),np.float32) if start is None else start.copy()
    g=cv2.cvtColor(B[i],cv2.COLOR_BGR2GRAY).astype(np.float32); t=np.sqrt(bl((g-bl(g,6))**2,6))
    for lim,sg in (((45,5),(25,2),(12,1)) if start is None else ((14,3),(8,1))):              # coarse lineup first, then finer
        u=big(tot); b=norm(cv2.remap(src,xx+u[...,0],yy+u[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)); aa=a.copy(); aa[h]=b[h]
        f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(aa,b,None)
        k=(~h)&(np.hypot(f[...,0],f[...,1])<lim)
        if i>=20: k[:int(sky(i))+12]=False
        w=k*np.clip((t/8)**2,0.003,1); s=small(w); v=small(f*w[...,None])
        v=bl(v,sg).reshape(h8,w8,2)/np.maximum(bl(s[...,0],sg)[...,None],1e-3); q=small(k)[...,0]
        tot=tot+spread(v,np.where(q>.4,q,0))
    return tot
def warpL(i,fl): u=big(fl); return cv2.remap(warp0(i),xx+u[...,0],yy+u[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
def gainfield(dst,src,hole,cut=None):
    k=(hole==0).astype(np.float32)
    if cut: k[:cut]=0
    s=small(k); a=small(dst*k[...,None]); b=small(src*k[...,None])
    return spread(np.log((a+1.5*s+1e-3)/(b+1.5*s+1e-3)),np.where(s[...,0]>.3,s[...,0],0))
def diffmask(i,F):
    d=np.abs(bl(B[i].astype(np.float32),1.5)-bl(F,1.5)).max(2); lum=bl(F,1.5).max(2)
    m=((d>9+.10*lum)&(rough(i)>0)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,el(3)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,el(16))
    n,l,st,_=cv2.connectedComponentsWithStats(m)
    if n>1: m=(l==1+st[1:,4].argmax()).astype(np.uint8)
    body=cv2.morphologyEx(m,cv2.MORPH_OPEN,el(14)); m[420:]=body[420:]      # drop thin false bits beside the dress
    for y in range(600,H):
        x=np.where(body[y])[0]
        if len(x): m[y,x.min():x.max()+1]=1
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m[:]=0; cv2.drawContours(m,c,-1,1,-1); return m
tsm=lambda A,s:np.apply_along_axis(lambda v:v,0,A) if s==0 else np.stack([sum(cv2.getGaussianKernel(4*s+1,s)[j+2*s,0]*A[min(max(n+j,0),len(A)-1)] for j in range(-2*s,2*s+1)) for n in range(len(A))]).astype(np.float32)
def mountains(ms):
    """carry each bit of mountain forward from the last moment it was visible"""
    P=[None]*N; cur=None
    for i in range(20,N):
        M=np.float32(T[max(i,K)-K]); inv=dict(flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        f=cv2.warpAffine(B[i].astype(np.float32),M,(W,H),**inv); h=cv2.warpAffine(cv2.dilate(ms[i],el(16)).astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        if cur is None: cur=f.copy()
        else:
            hh=(h>.02).astype(np.uint8); hh[285:]=1; g=np.exp(big(gainfield(f,cur,hh))); a=np.clip(bl(np.minimum(1,h*1.0),4),0,1)[...,None]
            cur=np.clip(f*(1-a)+np.clip(cur*g,0,255)*a,0,255)
        P[i]=cv2.warpAffine(cur,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return P
def main():
    ex=ThreadPoolExecutor(6); al=lambda fn:list(ex.map(fn,range(N)))
    ms=[rough(i) for i in range(N)]
    for ps in range(2):
        hole=[cv2.dilate((m>0).astype(np.uint8),el(10)) if ps else (m>0).astype(np.uint8) for m in ms]
        fl=list(ex.map(lambda i:flowfield(i,hole[i]),range(97)))
        for a in range(97,N,6): fl+=list(ex.map(lambda i:flowfield(i,hole[i],fl[a-1]),range(a,min(a+6,N))))
        fl=tsm(np.stack(fl),2)
        Ls=al(lambda i:warpL(i,fl[i]))
        cut=lambda i:int(sky(i))+10 if i>=20 else None
        gn=tsm(np.stack(al(lambda i:gainfield(B[i],Ls[i],hole[i],cut(i)))),2)
        Ls=al(lambda i:np.clip((Ls[i]+1.5)*np.exp(big(gn[i]))-1.5,0,255))
        P=mountains([(m>0).astype(np.uint8) for m in ms]) if ps else [None]*N
        def comp(i):
            if i<20: return Ls[i]
            if P[i] is None:   # first pass: only need a guess for the mask
                far=B[i].astype(np.float32) if i<K else f0.gain(cv2.warpAffine(B[K],T[i-K],(W,H)),B[i],hole[i]==0,30); e=far
            else: e=P[i]
            a=np.clip((sky(i)+6-yy)/14,0,1)[...,None]; return Ls[i]*(1-a)+e*a
        Fs=al(comp)
        if ps==0: ms=al(lambda i:diffmask(i,Fs[i])); ms=[np.max(ms[max(0,i-2):i+3],0) for i in range(N)]
        print("pass",ps,"girl covers %.1f%% to %.1f%% of the picture"%(100*min(m.astype(bool).mean() for m in ms),100*max(m.astype(bool).mean() for m in ms)),flush=True)
    def out(i):
        a=np.clip(bl(cv2.dilate(ms[i],el(13)).astype(np.float32),6)*1.5-.25,0,1)[...,None]
        rng=np.random.default_rng(i); o=B[i]*(1-a)+Fs[i]*a+rng.uniform(0,1,(H,W,1))
        return np.clip(o,0,255).astype(np.uint8)
    R=al(out)
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1280x720","-r","24","-i","-","-c:v","ffv1",O+"/clean720.mkv"],stdin=subprocess.PIPE)
    for o in R: p.stdin.write(o.tobytes())
    p.stdin.close(); print("ffmpeg",p.wait(),len(R))
    t=[R[i] for i in (0,45,75,120)]; cv2.imwrite(O+"/try.png",cv2.resize(np.vstack([np.hstack(t[:2]),np.hstack(t[2:])]),(1920,1080),interpolation=cv2.INTER_AREA))
    cv2.imwrite(O+"/masks.png",cv2.resize(np.hstack([ms[i]*255 for i in (0,45,75,120)]),(1920,270)))
main()
