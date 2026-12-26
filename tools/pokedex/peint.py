# Livre peint (Gemini) : retire les nuages des pages (fond uni, grain gardé), détoure le livre, fabrique la version PC et la version large du téléphone.
# Dans le jeu depuis nz-v37 : img/livre/ (livre, pages gauche et droite, versions -tel plus larges).
# python3 peint.py sortie -> livre.webp, livre-g.webp, livre-d.webp (pages qui tournent) et les mêmes en -tel
import sys,os,numpy as np,cv2
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));O=sys.argv[1]
a=cv2.imread(D+'/src-livre-gemini.jpg').astype(np.float32);h,w=a.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
PX0,PX1,PY0,PY1=94,1250,79,681
gold=((a[...,2]>a[...,0]*.95)&(a[...,2]>70)).astype(np.uint8);gold=cv2.dilate(gold,np.ones((5,5),np.uint8))
gold[(xx<100)|(xx>1244)|(yy<86)|(yy>674)]=0
lis=cv2.inpaint(a.astype(np.uint8),gold,5,cv2.INPAINT_TELEA).astype(np.float32);moy=cv2.GaussianBlur(lis,(0,0),5)
base=np.median(a[150:600,160:600].reshape(-1,3),0)*np.array([.84,.84,.86]);C=np.where(xx<672,382,962);r=np.hypot((xx-C)/330,(yy-380)/360)
fond=base*(1.10-.24*np.clip(r,0,1.35)**2)[...,None]
rng=np.random.default_rng(3);fib=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=5,sigmaY=.8);fib+=.8*cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=.8,sigmaY=4);fib/=fib.std()
f=lambda v,x0,x1:np.clip((v-x0)/(x1-x0),0,1)
k=np.minimum.reduce([f(xx,96,114),f(-xx,-1248,-1230),f(yy,81,98),f(-yy,-679,-662),f(np.abs(xx-672),6,34)]);k=(k*k*(3-2*k))[...,None]
out=a*(1-k)+(a-moy+fond*(1+.012*fib[...,None]))*k;out=np.clip(out,0,255)
# détourage : fond bleu nuit autour, puis ombre portée cuite dans l'image
m=np.zeros((h+2,w+2),np.uint8);im=cv2.GaussianBlur(a,(0,0),.8).astype(np.uint8)
al=np.ones((h,w),np.float32);bleu=(im[...,0].astype(int)>im[...,2]+4)|(im.max(2)<26);n,lab=cv2.connectedComponents(((bleu)&((xx<96)|(xx>1248)|(yy<79)|(yy>682))).astype(np.uint8),connectivity=4);al[np.isin(lab,[lab[2,2],lab[h-3,w-3]])]=0
al[(xx<50)|(xx>1294)|(yy<60)|(yy>701)]=0;al=cv2.morphologyEx(al,cv2.MORPH_OPEN,np.ones((3,3)));al=cv2.GaussianBlur(al,(0,0),.7)
def large(z,sup):  # étire seulement le milieu de chaque page
    if not sup:return z
    p=[z[:,:200],cv2.resize(z[:,200:560],(360+sup,h),interpolation=cv2.INTER_CUBIC),z[:,560:784],cv2.resize(z[:,784:1144],(360+sup,h),interpolation=cv2.INTER_CUBIC),z[:,1144:]];return np.concatenate(p,1)
K=1.6
for nom,sup in(('',0),('-tel',173)):
    o,b=large(out,sup),large(al,sup);W=o.shape[1];om=cv2.GaussianBlur(np.roll(b,14,0),(0,0),16)*.75;A=b+om*(1-b);rgb=o*(b/np.maximum(A,1e-3))[...,None]
    R=np.dstack([rgb[...,::-1],A*255]);R=cv2.resize(R,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC);Image.fromarray(np.clip(R,0,255).astype('uint8'),'RGBA').save(O+f'/livre{nom}.webp',quality=90,method=6)
    mi=672+sup;P=cv2.resize(o[...,::-1],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
    for c,x0,x1 in(('g',PX0,mi),('d',mi,PX1+2*sup)):Image.fromarray(np.clip(P[round(PY0*K):round(PY1*K),round(x0*K):round(x1*K)],0,255).astype('uint8')).save(O+f'/livre-{c}{nom}.webp',quality=90,method=6)
    print(nom,W,{q:os.path.getsize(O+f'/{q}{nom}.webp')//1024 for q in('livre','livre-g','livre-d')})
