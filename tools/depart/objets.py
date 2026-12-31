# planches Gemini (fond magenta) -> img/renc/depart-crochet, depart-lanterne, depart-lettre (fermée), depart-feuille (ouverte)
import cv2,numpy as np,os
R=os.path.dirname(os.path.abspath(__file__));A={f:cv2.imread(f'{R}/src/{f}-gemini.jpg').astype(np.float32) for f in('objets','crochet')};M=np.array([255,0,255],np.float32)
for n,(x0,y0,x1,y1),k in(('lanterne',(86,108,374,648),1),('lettre',(420,260,756,530),1),('feuille',(794,206,1266,558),3),('crochet',(158,183,867,852),1)):
    a=A['crochet' if n=='crochet' else 'objets']
    c=a[y0:y1,x0:x1];c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4) if k>1 else c
    m=np.minimum(c[...,0],c[...,2])-c[...,1];al=1-np.clip((m-28)/170,0,1);al=np.clip((al-.18)/.82,0,1)
    if k>1:al=cv2.GaussianBlur(al,(0,0),1.2);al=np.clip((al-.25)/.6,0,1)
    o=(c-(1-al[...,None])*M)/np.maximum(al[...,None],.25);o=np.clip(o,0,255);d=np.clip(np.minimum(o[...,0],o[...,2])-o[...,1]-4,0,None);o[...,0]-=d;o[...,2]-=d
    if k>1:o=np.clip(o+.5*(o-cv2.GaussianBlur(o,(0,0),2.2)),0,255)
    # la couleur du trait déborde sous les bords transparents : pas de liseré clair
    w=(al>.6).astype(np.float32);b=cv2.GaussianBlur(o*w[...,None],(0,0),3)/np.maximum(cv2.GaussianBlur(w,(0,0),3),1e-3)[...,None];o=np.where(al[...,None]>.6,o,b)
    # bord : le reste de magenta devient un trait brun
    e=cv2.distanceTransform((al>.5).astype(np.uint8),cv2.DIST_L2,5);r=2.2*k+1;z=np.clip((r+2-e)/2,0,1)[...,None];l=(o@np.array([.11,.59,.3],np.float32))[...,None];o=o*(1-z)+z*np.minimum(l,120)*np.array([.68,.88,1.08],np.float32)*(.8 if k>1 else 1)
    if n=='crochet':o=cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);al=cv2.resize(al,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    ys,xs=np.where(al>.3);g=np.dstack([o,al*255]).clip(0,255).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(f'{R}/../../img/renc/depart-{n}.webp',g,[cv2.IMWRITE_WEBP_QUALITY,88]);print(n,g.shape,os.path.getsize(f'{R}/../../img/renc/depart-{n}.webp'))
