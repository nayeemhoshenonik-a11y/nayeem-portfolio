import cv2,numpy as np,sys,json
from PIL import Image
D=sys.argv[1]; O=sys.argv[2]; W=int(sys.argv[3])
def rd(n):
    a=cv2.imread(f'{D}/{n}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535.; a=a[...,[2,1,0]+([3] if a.shape[2]==4 else [])]
    if n in('amb','l1','mask'): a=np.concatenate([a,a[:,::-1]],1)
    return a
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
enc=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
def save(a,n,q=84,w=W):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); h=round(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS) if w!=im.width else im
    im.save(f'{O}/{n}.webp',quality=q,method=6)
amb=lin(rd('amb')[...,:3]); l1=lin(rd('l1')[...,:3]); l0=lin(rd('l0')[...,:3]); 
if l0.shape!=amb.shape: raise SystemExit(f'{l0.shape} {amb.shape}')
l2=l0[:,::-1]
s=l0+l1+l2
lum=lambda a:a@np.array([.2,.6,.2],np.float32)
wt=np.stack([lum(l0),lum(l1),lum(l2)],-1); wt=cv2.GaussianBlur(wt,(0,0),W/220); wt/=wt.sum(-1,keepdims=True)+1e-6
k=np.percentile(s.max(-1),99.6); print('light scale',k,'amb max',np.percentile(amb.max(-1),99.8)); s=np.minimum(s/k,1)
save(enc(amb),'amb'); save(enc(s),'light'); save(wt,'mix',80,480)
m=rd('mask'); g=m[...,1]>.5; ys,xs=np.where(g); H,WW=g.shape; print('screen',xs.min()/WW,ys.min()/H,(xs.max()+1)/WW,(ys.max()+1)/H,'aspect',WW/H)
vy=np.where((m[...,0]>.5).any(1))[0].max()+3; mm=m[:vy,:,0]; print('mask h',vy/H); save(np.repeat(mm[...,None],3,2),'val',80,W//2)
d=cv2.imread(f'{D}/drape.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535.; d=d[...,[2,1,0,3]]; a=d[...,3]; ys,xs=np.where(a>.02); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
c=d[y0:y1,x0:x1]; print('drape',x0/WW,y0/H,x1/WW,y1/H)
im=Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)); im=im.resize((round(im.width*W/WW),round(im.height*W/WW)),Image.LANCZOS) if W!=WW else im; im.save(f'{O}/drape.webp',quality=84,method=6)
f=amb+s*k*np.array([.5,.62,1.])*.9; f=f/(1+f*.35); Image.fromarray((np.clip(enc(f),0,1)*255).astype(np.uint8)).save(f'{O}/still.webp',quality=82,method=6)
