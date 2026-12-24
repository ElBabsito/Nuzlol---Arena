# Fabrique les images du voyageur à partir des images Gemini : décor terre et neige, 6 visages (une planche par décor), lanterne détourée.
# usage : python3 images.py terre.jpg neige.jpg visages.jpg lanterne.jpg dossier_sortie
import sys,cv2,numpy as np
from PIL import Image
T,N,G,L=[cv2.imread(p) for p in sys.argv[1:5]];O=sys.argv[5]
sav=lambda a,n,q=88:Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA if a.shape[2]==4 else cv2.COLOR_BGR2RGB)).save(f'{O}/{n}.webp',quality=q,method=6)
g=lambda a:cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
for n,(y0,y1,x0,x1) in dict(visage=(100,240,615,730),main_g=(195,270,392,452),main_d=(195,270,888,952),gemme=(265,325,640,705),corps=(320,640,560,780)).items():
    W=np.eye(2,3,dtype=np.float32);cc,W=cv2.findTransformECC(g(T)[y0:y1,x0:x1],g(N)[y0:y1,x0:x1],W,cv2.MOTION_TRANSLATION,(3,200,1e-6),None,5);print('neige/terre',n,'%.4f'%cc,W[:,2].round(2))
sav(T,'voyageur-terre');sav(N,'voyageur-neige')
Z=4/3;S=320;h,w=G.shape[0]//2,G.shape[1]//3
WT={}
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)/Z
r=np.sqrt(((xx-121)/47)**2+((yy-139)/62)**2);m=cv2.GaussianBlur(np.clip((1.04-r)/.14,0,1),(0,0),2);em=((r>1.15)&(yy>20)).astype(np.uint8)*255;ring=(r>.95)&(r<1.2)
for nom,B in (('terre',T),('neige',N)):# les deux décors se superposent : même calage
    b=cv2.resize(B[18:258,552:792],(S,S),interpolation=cv2.INTER_CUBIC);R=[]
    for i in range(6):
        c=cv2.resize(G[(i//3)*h:(i//3+1)*h,(i%3)*w:(i%3+1)*w],(S,S),interpolation=cv2.INTER_AREA);W=np.eye(2,3,dtype=np.float32)
        if nom=='terre':cc,W=cv2.findTransformECC(g(b),g(c),W,cv2.MOTION_AFFINE,(3,200,1e-7),em,5);WT[i]=W;print(i,'%.4f'%cc,W[:,2].round(2))
        W=WT[i]
        c=cv2.warpAffine(c,W,(S,S),flags=cv2.INTER_CUBIC+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        c=np.clip(c+(b[ring].astype(float).mean(0)-c[ring].mean(0)),0,255)
        a=np.dstack([c,m*255]).astype(np.uint8);R.append(a[56:264,72:248])# 176 x 208, visage seul
    sav(np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]),f'voyageur-visages-{nom}',90)
f=L.astype(np.float32);ex=f[...,1]-np.maximum(f[...,0],f[...,2]);a=1-np.clip((ex-20)/170,0,1);a[a<.06]=0
gd=np.minimum(f[...,1],np.maximum(f[...,0],f[...,2])*.97+3);c=np.dstack([f[...,0],gd,f[...,2]])
c=np.where(a[...,None]<.98,np.clip(c/np.maximum(a[...,None],.35)*.8,0,120),c)
ys,xs=np.where(a>.5);o=np.dstack([c,a*255]).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1];print('lanterne',o.shape)
sav(cv2.resize(o,(448,round(448*o.shape[0]/o.shape[1])),interpolation=cv2.INTER_AREA),'voyageur-lanterne',90)
