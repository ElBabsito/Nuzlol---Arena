# objets : découpe une planche Gemini 3 x 3 sur fond magenta en icônes de 256 px. python3 icones.py 1|2 -> img/ev/obj-NOM.webp
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(H));N=sys.argv[1]
NOMS={'1':['choc1','choc2','choc3','cad1','cad2','cad3','ent1','ent2','ent3'],'2':['filet1','filet2','fil','tente','piment','boussole','piece','pieces','marchand'],'sac':['ferme','ouvert']}[N]
I=np.asarray(Image.open(f'{H}/src/planche-{N}.jpg').convert('RGB')).astype(float);h,w=I.shape[:2];bg=np.median(I[:12].reshape(-1,3),0)
m=np.minimum(I[...,0],I[...,2])-I[...,1];m0=min(bg[0],bg[2])-bg[1];a=1-np.clip((m/m0-.07)/.86,0,1)
C=(I-(1-a[...,None])*bg)/np.maximum(a[...,None],.08)
# même taille d'objet dans une famille (le corps de la chope, la boîte du cadeau, le mannequin) et même ligne de sol : échelles mesurées sur la planche
ECH={'choc1':.880,'choc2':.790,'cad1':1.03,'cad2':.876,'ent1':.785,'ent2':.785,'ent3':.785} if N=='1' else {};DX={};BAS=247
# fils fins (mailles, fil) : trop minces pour le nettoyage général, leur teinte est imposée (rouge et bleu au plus, par rapport au vert)
FINS={'filet1':(1.17,.74),'filet2':(1.36,.5),'fil':(1.38,.5)} if N=='2' else {}
# reste de magenta sur les bords et dans la vapeur : ramené au vert + 12
# bord : le vert n'est pas touché par le magenta, il donne la clarté ; trait sombre -> brun, vapeur -> crème, bleu gardé bleu
b=nd.binary_dilation(a<.985,iterations=2);C=np.clip(C,0,255);r,g,u=C[...,0],C[...,1],C[...,2];bleu=u>r*1.25;so=np.clip((95-g)/45,0,1);r1=np.minimum(r,g*1.55+10);r=r*(1-so)+r1*so;u=np.where(bleu,u,np.minimum(u,g*.86+4));cl=np.clip((g-150)/40,0,1);r=r*(1-cl)+np.minimum(r,g*1.07+3)*cl;u=np.where((cl>0)&~bleu,np.minimum(C[...,2],g*(.86+.06*cl)+4),u)
C=np.where(b[...,None],np.dstack([r,g,u]),C);C=np.clip(C,0,255);a[a<.05]=0
A=np.dstack([C,a*255]).astype(np.uint8)
if N=='sac':   # python3 icones.py sac : les deux états, même cadre et même échelle (ils se superposent)
    g=w//2;B=[A[:,:g],A[:,g:]];bb=[Image.fromarray(q).getchannel('A').point(lambda v:255*(v>12)).getbbox() for q in B];T=[q[2]-q[0] for q in bb];hh=max(q[3] for q in bb)-min(q[1] for q in bb);y0=min(q[1] for q in bb);L=max(T);z=250/max(L,hh)
    for q,c,n in zip(B,bb,NOMS):
        cx=c[0];im=Image.fromarray(q[y0:y0+hh,cx:min(cx+L,q.shape[1])]).convert('RGBa');im=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS).convert('RGBA');o=Image.new('RGBA',(256,256));o.paste(im,((256-round(L*z))//2,(256-im.height)//2));o.save(f'{R}/img/ic/sac-voyage-{n}.webp',quality=90,method=6);print(n,c,im.size)
        Z=548/max(L,hh);G=Image.fromarray(q[y0:y0+hh,cx:min(cx+L,q.shape[1])]).convert('RGBa');G=G.resize((round(G.width*Z),round(G.height*Z)),Image.LANCZOS).convert('RGBA');o=Image.new('RGBA',(560,560));o.paste(G,((560-round(L*Z))//2,(560-G.height)//2));o.save(f'{R}/img/ic/sac-voyage-{n}-g.webp',quality=88,method=6)  # en grand, pour l'écran du sac
    sys.exit()
# chaque morceau va dans la case qui contient son centre (rien n'est coupé)
L,n=nd.label(a>.05,np.ones((3,3)));ctr=nd.center_of_mass(a>.05,L,range(1,n+1));S=nd.sum(a>.05,L,range(1,n+1));case=np.full(n+1,-1)
for i,(y,x) in enumerate(ctr):
    if S[i]>25:case[i+1]=int(y*3/h)*3+int(x*3/w)
K=case[L]
for i,nom in enumerate(NOMS):
    M=(K==i)&(L>0);ys,xs=np.where(M);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;P=A[y0:y1,x0:x1].copy();P[...,3][~M[y0:y1,x0:x1]]=0
    if nom in FINS:
        kr,kb=FINS[nom];f=P[...,:3].astype(float);d=(b[y0:y1,x0:x1]&(f[...,0]>f[...,1]*1.02))|((f[...,2]>f[...,1]*.9)&(f[...,0]>f[...,1]*1.1));P[...,0]=np.where(d,np.minimum(f[...,0],f[...,1]*kr+6),f[...,0]).astype(np.uint8);P[...,2]=np.where(d,np.minimum(f[...,2],f[...,1]*kb+6),f[...,2]).astype(np.uint8)
   
    im=Image.fromarray(P).convert('RGBa');z=ECH.get(nom,236/max(im.size));im=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS).convert('RGBA');o=Image.new('RGBA',(256,256));o.paste(im,((256-im.width)//2+DX.get(nom,0),BAS-im.height if nom in ECH else (256-im.height)//2));o.save(f'{R}/img/ev/obj-{nom}.webp',quality=90,method=6);print(nom,im.size,len(xs))
