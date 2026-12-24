# Fabrique les images de l'écran de la game (entrée d'arène) à partir des images Gemini : décors terre et neige, herse détourée (fond vert), étoiles du ciel.
# usage : python3 images.py terre.jpg neige.jpg herse.jpg dossier_sortie
import sys,cv2,numpy as np
from PIL import Image
T,N,H=[cv2.imread(p) for p in sys.argv[1:4]];O=sys.argv[4]
g=lambda a:cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
T,N=[cv2.resize(a,(1344,756)) if a.shape[:2]!=(756,1344) else a for a in (T,N)]
for n,(y0,y1,x0,x1) in dict(arche=(80,640,430,910),gauche=(260,650,260,400),droite=(260,650,950,1090)).items():
    cc,W=cv2.findTransformECC(g(T)[y0:y1,x0:x1],g(N)[y0:y1,x0:x1],np.eye(2,3,dtype=np.float32),cv2.MOTION_TRANSLATION,(3,200,1e-6),None,5);print('neige/terre',n,'%.4f'%cc,W[:,2].round(2))
for a,n in ((T,'terre'),(N,'neige')):Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB)).save(f'{O}/arene-{n}.webp',quality=90,method=6)
a=H.astype(np.float32);b,v,r=a[...,0],a[...,1],a[...,2];ex=v-np.maximum(r,b);al=np.clip(1-(ex-18)/150,0,1);al[al<.06]=0
o=np.dstack([r,np.minimum(v,np.maximum(r,b)),b,al*255]).clip(0,255).astype(np.uint8);ys,xs=np.where(al>.15);o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
i=Image.fromarray(o,'RGBA');print('herse',i.size);i.resize((840,round(840*i.height/i.width)),Image.LANCZOS).save(f'{O}/arene-herse.webp',quality=88,method=6)
f=g(T).astype(np.float32);d=f-cv2.GaussianBlur(f,(0,0),6);d[215:]=0;d[:,380:965]=0;m=(d==cv2.dilate(d,np.ones((13,13))))&(d>70);ys,xs=np.where(m);k=np.argsort(-d[ys,xs])[:34];print('['+','.join(f'[{xs[j]},{ys[j]}]' for j in k)+']')
