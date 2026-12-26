"""S18, step 1: line the empty stage (start of S03) up with every frame.
usage: s18_align.py <clips folder> <work folder>"""
import cv2, numpy as np, sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from common import load
C,O=sys.argv[1:3]; W,Hh=1280,720
A=load(C+"/S03_seedance2.5_t1.mp4"); B=load(C+"/S18_seedance2.5_t1.mp4")
ref=np.median(np.stack(A[:12]),0).astype(np.uint8)
cl=cv2.createCLAHE(4,(8,8)); g=lambda x:cl.apply(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY))
s=cv2.SIFT_create(6000,contrastThreshold=0.01); bf=cv2.BFMatcher()
m=np.zeros((Hh,W),np.uint8); m[250:]=255; m[:,470:760]=0       # below the skyline, away from the girl
F=[s.detectAndCompute(g(x),m) for x in B]; R=s.detectAndCompute(g(ref),m)
def sim(p,q):
    M=[a for a,b in bf.knnMatch(p[1],q[1],k=2) if a.distance<.75*b.distance]
    a=np.float32([p[0][x.queryIdx].pt for x in M]); b=np.float32([q[0][x.trainIdx].pt for x in M])
    h,i=cv2.estimateAffinePartial2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=2,maxIters=5000); return h,int(i.sum())
P=[]; 
# frame -> key frame 8 before -> ... -> frame 0 -> empty stage
to3=lambda h:np.vstack([h,[0,0,1]])
G=[None]*len(B); h,n=sim(F[0],R); G[0]=to3(h); print("0->empty",n)
for i in range(1,len(B)):
    j=max(0,(i-1)//10*10); h,n=sim(F[i],F[j]); G[i]=G[j]@to3(h)
G=np.stack(G)
sc=np.hypot(G[:,0,0],G[:,1,0]); print("scale",np.round(sc[::20],3),"rot",np.round(np.degrees(np.arctan2(G[:,1,0],G[:,0,0]))[::20],2))
# smooth over time
k=cv2.getGaussianKernel(9,2).ravel(); S=G.copy()
for a in range(2):
    for b in range(3): S[:,a,b]=np.convolve(np.pad(G[:,a,b],4,mode="edge") if 0 else np.concatenate([2*G[0,a,b]-G[4:0:-1,a,b],G[:,a,b],2*G[-1,a,b]-G[-2:-6:-1,a,b]]),k,"valid")
print("jitter px",np.abs(S-G)[:,:2,2].max(0))
np.save(O+"/G.npy",S); cv2.imwrite(O+"/ref.png",ref)
t=[]
for i in (20,60,90,120):
    w=cv2.warpAffine(ref,np.linalg.inv(S[i])[:2],(W,Hh),flags=cv2.INTER_CUBIC)
    x=np.where((np.add.outer(np.arange(Hh)//60,np.arange(W)//80)%2)[...,None]==0,B[i],w); t.append(x)
cv2.imwrite(O+"/check.png",cv2.resize(np.vstack([np.hstack(t[:2]),np.hstack(t[2:])]),(1920,1080),interpolation=cv2.INTER_AREA))
