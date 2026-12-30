# frames -> a loop that swings to and fro, 6 s at 30 fps; neighbours are blended so it stays smooth
import cv2,numpy as np,subprocess,sys,os,math
from PIL import Image
O='../../assets/props/'
for n in sys.argv[1:] or 'restaurants healthcare gyms salons fashion-retail food-brands architecture education tech automotive luxury other'.split():
    D=f'r/t_{n}'; f=sorted(os.listdir(D)) if os.path.isdir(D) else []
    if len(f)<22: print('wait',n,len(f)); continue
    A=[cv2.imread(f'{D}/{x}')[...,:3].astype(np.float32) for x in f]; N=len(A); h,w=A[0].shape[:2]
    flow=[cv2.calcOpticalFlowFarneback(cv2.cvtColor(A[i].astype(np.uint8),6),cv2.cvtColor(A[i+1].astype(np.uint8),6),None,.5,4,21,4,7,1.5,0) for i in range(N-1)]
    back=[cv2.calcOpticalFlowFarneback(cv2.cvtColor(A[i+1].astype(np.uint8),6),cv2.cvtColor(A[i].astype(np.uint8),6),None,.5,4,21,4,7,1.5,0) for i in range(N-1)]
    gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','libx264','-preset','veryslow','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',O+n+'.mp4'],stdin=subprocess.PIPE)
    T=192
    for t in range(T):
        x=(N-1)*(.5-.5*math.cos(2*math.pi*(t/T+.25))); i=min(N-2,int(x)); k=x-i
        a=cv2.remap(A[i],gx-flow[i][...,0]*k,gy-flow[i][...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); b=cv2.remap(A[i+1],gx-back[i][...,0]*(1-k),gy-back[i][...,1]*(1-k),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        fr=a*(1-k)+b*k
        if t==0: Image.fromarray(np.clip(fr,0,255).astype(np.uint8)[...,::-1]).save(O+n+'.webp',quality=84,method=6)
        p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); c=A[N//2][8:60,8:200].mean((0,1))[::-1]; print(n,os.path.getsize(O+n+'.mp4')//1024,'KB top colour #%02X%02X%02X'%tuple(int(v) for v in c))
