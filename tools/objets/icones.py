# objets : découpe une planche Gemini 3 x 3 sur fond magenta en icônes de 256 px. python3 icones.py 1|2 -> img/ev/obj-NOM.webp
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(H));N=sys.argv[1]
NOMS={'1':['choc1','choc2','choc3','cad1','cad2','cad3','ent1','ent2','ent3'],'2':['filet1','filet2','fil','tente','piment','boussole','piece','pieces','marchand']}[N]
I=np.asarray(Image.open(f'{H}/src/planche-{N}.jpg').convert('RGB')).astype(float);h,w=I.shape[:2];bg=np.median(I[:12].reshape(-1,3),0)
m=np.minimum(I[...,0],I[...,2])-I[...,1];m0=min(bg[0],bg[2])-bg[1];a=1-np.clip((m/m0-.07)/.86,0,1)
C=(I-(1-a[...,None])*bg)/np.maximum(a[...,None],.08)
# reste de magenta sur les bords et dans la vapeur : ramené au vert + 12
b=nd.binary_dilation(a<.97,iterations=3);ex=np.clip(np.minimum(C[...,0],C[...,2])-C[...,1]-12,0,None)*b;C[...,0]-=ex;C[...,2]-=ex;C=np.clip(C,0,255);chaud=b&(C[...,0]>C[...,2]*.9);C[...,2]=np.where(chaud,np.minimum(C[...,2],C[...,1]+2),C[...,2]);cl=chaud&(C[...,1]>165);C[...,0]=np.where(cl,np.minimum(C[...,0],C[...,1]*1.1),C[...,0]);a[a<.05]=0
A=np.dstack([C,a*255]).astype(np.uint8)
# chaque morceau va dans la case qui contient son centre (rien n'est coupé)
L,n=nd.label(a>.05,np.ones((3,3)));ctr=nd.center_of_mass(a>.05,L,range(1,n+1));S=nd.sum(a>.05,L,range(1,n+1));case=np.full(n+1,-1)
for i,(y,x) in enumerate(ctr):
    if S[i]>25:case[i+1]=int(y*3/h)*3+int(x*3/w)
K=case[L]
for i,nom in enumerate(NOMS):
    M=(K==i)&(L>0);ys,xs=np.where(M);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;P=A[y0:y1,x0:x1].copy();P[...,3][~M[y0:y1,x0:x1]]=0
    im=Image.fromarray(P).convert('RGBa');z=236/max(im.size);im=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS).convert('RGBA');o=Image.new('RGBA',(256,256));o.paste(im,((256-im.width)//2,(256-im.height)//2));o.save(f'{R}/img/ev/obj-{nom}.webp',quality=90,method=6);print(nom,im.size,len(xs))
