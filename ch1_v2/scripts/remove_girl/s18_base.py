"""S18: loading, mountain line-up and helpers used by s18_fill.py. Not run on its own."""
import cv2, numpy as np, sys, subprocess
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from common import load
C,O=sys.argv[1:3]; W,H=1280,720; K=50
B=load(C+"/S18_seedance2.5_t1.mp4"); N=len(B); G=np.load(O+"/G.npy"); ref=cv2.imread(O+"/ref.png")
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
bl=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def rough(i):
    u=i/(N-1); m=np.zeros((H,W),np.uint8)
    x0,x1,y0=int(535-65*u),int(750+45*u),int(265-105*min(1,max(0,(i-15)/80)))
    m[275:,x0:x1]=255
    m[y0:275,int(604-52*u):int(672+28*u)]=255
    m[y0+150:,x0-25:x1+25]=255
    return m
def norm(x):   # local contrast, so brightness changes do not matter
    g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32); a=bl(g,12); s=np.sqrt(bl((g-a)**2,12))+2
    return np.clip(128+45*(g-a)/s,0,255).astype(np.uint8)
def refine(src,dst,keep,sig=45):   # nudge src onto dst, smooth, using only the kept area
    a=norm(dst); b=norm(src); a[~keep]=b[~keep]
    f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(a,b,None); mag=np.hypot(f[...,0],f[...,1]); w=(keep&(mag<14)).astype(np.float32)
    w*=np.clip(np.abs(cv2.Laplacian(bl(a.astype(np.float32),1.5),cv2.CV_32F))/4,0.02,1)
    d=bl(w,sig)+1e-4; f=np.dstack([bl(f[...,c]*w,sig)/d for c in (0,1)])
    return cv2.remap(src,xx+f[...,0],yy+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def gain(src,dst,keep,sig):
    k=keep.astype(np.float32)[...,None]; s=src.astype(np.float32); d=dst.astype(np.float32)
    n=bl(d*k,sig)+bl(k[...,0],sig)[...,None]*2+1e-3; m=bl(s*k,sig)+bl(k[...,0],sig)[...,None]*2+1e-3
    return np.clip(s*np.clip(n/m,.4,4),0,255)
# mountains: far away, so they get their own lineup
s=cv2.SIFT_create(4000,contrastThreshold=0.008); bf=cv2.BFMatcher(); cl=cv2.createCLAHE(4,(8,8))
def feats(i):
    m=np.zeros((H,W),np.uint8); m[60:275]=255
    for a,b in ((90,215),(300,470),(495,590),(705,850),(960,1140)): m[:,a:b]=0
    m[rough(i)>0]=0; m[120:240,590:705]=255 if i<62 else 0
    return s.detectAndCompute(cl.apply(cv2.cvtColor(B[i],cv2.COLOR_BGR2GRAY)),m)
fk=feats(K); MT={}
for i in range(K,N):
    f=feats(i); q=[a for a,b in bf.knnMatch(fk[1],f[1],k=2) if a.distance<.8*b.distance]
    a=np.float32([fk[0][x.queryIdx].pt for x in q]); b=np.float32([f[0][x.trainIdx].pt for x in q])
    h,inl=cv2.estimateAffinePartial2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=2,maxIters=5000); MT[i]=h
    if i%20==10: print("mountain",i,len(q),int(inl.sum()),np.round(h.ravel(),3))
T=np.stack([MT[i] for i in range(K,N)]); k=cv2.getGaussianKernel(13,3).ravel()
for a in range(2):
    for b in range(3):
        v=T[:,a,b]; T[:,a,b]=np.convolve(np.concatenate([2*v[0]-v[6:0:-1],v,2*v[-1]-v[-2:-8:-1]]),k,"valid")
def make(i):
    f=B[i]; keep=rough(i)==0
    L=cv2.warpAffine(ref,np.linalg.inv(G[i])[:2],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    L=refine(L,f,keep); L=gain(L,f,keep,38)
    F=L
    if i>=20:
        j=max(i,K); Mt=cv2.warpAffine(B[K],T[j-K],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        base=T[j-K][1,1]*262+T[j-K][1,2]            # where the mountains meet the dark tree line
        far=keep.copy(); far[int(base):]=False
        Mt=gain(Mt,f,far,30)
        a=np.clip((base+4-yy)/16,0,1)[...,None]
        F=L*(1-a)+Mt*a
    return f,F,keep
def mask(f,F,i):
    d=np.abs(bl(f.astype(np.float32),1.2)-bl(F.astype(np.float32),1.2)).max(2)
    m=((d>11)&(rough(i)>0)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(m); 
    if n>1: m=(l==1+st[1:,4].argmax()).astype(np.uint8)
    return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))
if __name__=="__main__":
    only=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else None
    rng=only or range(N)
    from concurrent.futures import ThreadPoolExecutor
    cv2.setNumThreads(2)
    def one(i):
        f,F,_=make(i); return i,f,F,mask(f,F,i)
    with ThreadPoolExecutor(6) as ex: R=list(ex.map(one,rng))
    ms=[r[3] for r in R]; out=[]
    for n,(i,f,F,_) in enumerate(R):
        m=np.max(ms[max(0,n-3):n+4],0) if not only else ms[n]          # steady over time
        a=bl(m.astype(np.float32),7)[...,None]; a=np.clip(a*1.6-.3,0,1)
        o=np.clip(f*(1-a)+F*a+.5,0,255).astype(np.uint8); out.append(o)
    if only:
        cv2.imwrite(O+"/try.png",cv2.resize(np.vstack([np.hstack(out[:2]),np.hstack(out[2:4])]),(1920,1080),interpolation=cv2.INTER_AREA))
        cv2.imwrite(O+"/masks.png",cv2.resize(np.hstack([r[3]*255 for r in R]),(1920,270)))
    else:
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1280x720","-r","24","-i","-","-c:v","ffv1",O+"/clean720.mkv"],stdin=subprocess.PIPE)
        for o in out: p.stdin.write(o.tobytes())
        p.stdin.close(); print("ffmpeg",p.wait(),len(out))
