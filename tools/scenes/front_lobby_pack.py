# façade and lobby passes -> web textures. usage: fpack.py f|l  srcdir  width
import cv2,numpy as np,sys
from PIL import Image
sys.path.insert(0,'.')
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); enc=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
k,D,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); O='../../assets/'
rd=lambda n:cv2.imread(f'{D}/{n}.png',-1)[...,2::-1].astype(np.float32)/65535
def sv(a,p,q=82,w=W):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); im=im if im.width==w else im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); im.save(p,quality=q,method=6)
import os
if k=='f':
    os.makedirs(O+'front',exist_ok=True); tot=0
    for n in('amb','sign','marq','post'): a=lin(rd('f_'+n)); tot=tot+a; sv(enc(a),O+f'front/{n}.webp',80)
    f=tot/(1+.25*tot); sv(enc(f),O+'front/lit.webp',80); sv(enc(f),O+'front/lit-s.webp',76,1100)
    try:
        b=cv2.imread(f'{D}/f_bulb.png',-1)[...,2::-1].astype(np.float32); b/=b.max(); g=cv2.GaussianBlur(b,(0,0),W/420)*2.2+b; sv(np.clip(g,0,1),O+'front/bulb.webp',70,W//2 if W>1500 else W)
    except Exception as e: print('no bulb',e)
else:
    os.makedirs(O+'lobby',exist_ok=True); a=lin(rd('l_amb')); a=a*1.12; sv(enc(a/(1+.12*a)),O+'lobby/room.webp',82)
    g=lin(rd('l_glow')).max(-1); g=g/np.percentile(g,99.7); g=np.clip(g*1.3-.10,0,1)**(1/1.25); h,w=g.shape; im=np.dstack([np.ones((h,w,3)),g]); Image.fromarray((im*255).astype(np.uint8)).resize((900,round(900*h/w)),Image.LANCZOS).save(O+'lobby/glow.webp',quality=70,method=6,alpha_quality=80)
if k=='f':   # closing shot, with the posters in their cases
    P=[('aria-max',.20554,.49749,.07279,.17794),('weeby',.55932,.49749,.07279,.17794),('bubba',.08202,.50155,.07112,.17384),('vauclair',.68652,.50155,.07112,.17384),('strata',.80742,.50155,.07112,.17384)]
    for n,q,o in(('amb',.16,'end-off'),('lit',.95,'end-on')):
        im=Image.open(O+f'front/{n}.webp').convert('RGB'); W2,H2=im.size
        for s,x,y,w,h in P:
            p=Image.open(O+f'front/p-{s}.webp').convert('RGB').resize((round(w*W2)+1,round(h*H2)+1),Image.LANCZOS); im.paste(p.point(lambda v:int(v*q)),(round(x*W2),round(y*H2)))
        im.resize((1800,round(1800*H2/W2)),Image.LANCZOS).save(O+f'front/{o}.webp',quality=80,method=6)
else:
    g2=np.clip(g*1.0,0,1)
