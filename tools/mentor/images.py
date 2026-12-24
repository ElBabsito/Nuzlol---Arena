# Fabrique les images du mentor à partir des images Gemini : décors terre (foyer remonté) et neige, 6 visages par décor, 2 étoiles détourées, liste des étoiles du ciel.
# usage : python3 images.py terre.jpg neige.jpg visages.jpg etoiles.jpg dossier_sortie
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFilter
T,N,G,L=[cv2.imread(p) for p in sys.argv[1:5]];O=sys.argv[5]
sav=lambda a,n,q=88:Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA if a.shape[2]==4 else cv2.COLOR_BGR2RGB)).save(f'{O}/{n}.webp',quality=q,method=6)
g=lambda a:cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
# foyer remonté de 58 px (sinon caché par les cartes) ; le décor neige a été généré à partir de cette version
im=Image.fromarray(cv2.cvtColor(T,cv2.COLOR_BGR2RGB)).resize((1344,756),Image.LANCZOS);dy=58
m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse((62,425,362,618),fill=255);m=m.filter(ImageFilter.GaussianBlur(11))
u=Image.new('RGB',im.size);u.paste(im,(0,-dy));mm=Image.new('L',im.size,0);mm.paste(m,(0,-dy))
s=im.crop((60,618,366,690)).resize((306,120));p=Image.new('L',(306,120),0);ImageDraw.Draw(p).rectangle((22,18,284,104),fill=255);im.paste(s,(60,520),p.filter(ImageFilter.GaussianBlur(12)));im.paste(u,(0,0),mm)
T=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);N=cv2.resize(N,(1344,756))
for n,(y0,y1,x0,x1) in dict(visage=(100,240,615,730),livre=(330,560,390,950),mains=(330,420,390,460),foyer=(420,560,80,350)).items():
    W=np.eye(2,3,dtype=np.float32);cc,W=cv2.findTransformECC(g(T)[y0:y1,x0:x1],g(N)[y0:y1,x0:x1],W,cv2.MOTION_TRANSLATION,(3,200,1e-6),None,5);print('neige/terre',n,'%.4f'%cc,W[:,2].round(2))
sav(T,'mentor-terre');sav(N,'mentor-neige')
Z=4/3;S=320;h,w=G.shape[0]/2,G.shape[1]/3;yy,xx=np.mgrid[0:S,0:S].astype(np.float32)/Z
r=np.sqrt(((xx-120)/47)**2+((yy-122)/62)**2);m=cv2.GaussianBlur(np.clip((1.05-r)/.16,0,1),(0,0),2);em=(r>1.12).astype(np.uint8)*255;ring=(r>.95)&(r<1.2);WT={}
for nom,B in (('terre',T),('neige',N)):
    b=cv2.resize(B[20:260,552:792],(S,S),interpolation=cv2.INTER_CUBIC);R=[]
    for i in range(6):
        x=round((i%3)*w)+3;y=round((i//3)*h)+3;c=cv2.resize(G[y:y+round(h)-6,x:x+round(w)-6],(S,S),interpolation=cv2.INTER_AREA)
        if nom=='terre':cc,WT[i]=cv2.findTransformECC(g(b),g(c),np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(3,200,1e-7),em,5);print(i,'%.4f'%cc)
        c=cv2.warpAffine(c,WT[i],(S,S),flags=cv2.INTER_CUBIC+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);c=np.clip(c+(b[ring].astype(float).mean(0)-c[ring].mean(0)),0,255)
        R.append(np.dstack([c,m*255]).astype(np.uint8)[56:264,72:248])
    sav(np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]),f'mentor-visages-{nom}',90)
L=L.astype(np.float32);w=L.shape[1]//2
for n,f in (('etoile',L[:,:w]),('etoile-or',L[:,w:])):
    ex=f[...,1]-np.maximum(f[...,0],f[...,2]);a=1-np.clip((ex-25)/170,0,1);a[a<.08]=0
    k,lab,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));j=1+st[1:,4].argmax();a*=cv2.dilate((lab==j).astype(np.uint8),np.ones((5,5)))
    c=np.dstack([f[...,0],np.minimum(f[...,1],np.maximum(f[...,0],f[...,2])*.98),f[...,2]]);inn=cv2.erode((a>.97).astype(np.uint8),np.ones((3,3)))
    nc=cv2.inpaint(np.clip(c,0,255).astype(np.uint8),((a>0)&(inn==0)).astype(np.uint8),3,cv2.INPAINT_TELEA);c=np.where((a<.97)[...,None],nc,c);ys,xs=np.where(a>.5)
    o=np.dstack([c,a*255]).astype(np.uint8)[ys.min()-2:ys.max()+3,xs.min()-2:xs.max()+3];s=max(o.shape[:2]);q=np.zeros((s,s,4),np.uint8);y=(s-o.shape[0])//2;x=(s-o.shape[1])//2;q[y:y+o.shape[0],x:x+o.shape[1]]=o
    sav(cv2.resize(q,(384,384),interpolation=cv2.INTER_AREA),f'mentor-{n}',90)
for nom,B in (('terre',T),('neige',N)):
    a=g(B).astype(np.float32);d=a-cv2.GaussianBlur(a,(0,0),6);d[270:]=0;d[:,560:785]=0;mx=(d==cv2.dilate(d,np.ones((13,13))))&(d>70);ys,xs=np.where(mx);k=np.argsort(-d[ys,xs])[:36];print(nom,'['+','.join(f'[{xs[i]},{ys[i]}]' for i in k)+']')
