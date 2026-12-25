# img/renc/arene-marches-<decor>.webp : les 6 marches de l'escalier, découpées dans l'image Gemini (fond vert), de la 6e place (gauche) à la 1re
# usage : python3 marches.py terre src/escalier.jpg   (même cadrage pour neige)
# Les colonnes de l'image sont trop hautes pour l'écran : on garde la dalle, le panneau et le pied, en coupant sur les joints des pierres.
import cv2,numpy as np,sys,os
D=os.path.dirname(os.path.abspath(__file__));K=2;W=168
X=[55,269,483,698,912,1125];Y0=[484,399,316,232,147,63];BAS=671
JOINT=[144,146,146,146,146,146]      # bas du panneau (depuis le haut de la marche)
PIED=[42,50,50,50,101,100]           # hauteur gardée en bas (1 ou 2 rangs)
OTE=[58,46,23,0,26,0]                # rangs de pixels retirés au milieu du panneau
H=[JOINT[i]-OTE[i]+PIED[i] for i in range(6)]
def marches(dec,src):
    a=cv2.imread(src).astype(np.float32);assert a.shape[:2]==(756,1344),a.shape
    b,g,r=a[...,0],a[...,1],a[...,2];mx=np.maximum(r,b);al=1-np.clip((g-mx-55)/110,0,1);fd=(al<.99).astype(np.uint8);bord=cv2.dilate(fd,np.ones((7,7),np.uint8))>0;al=np.where(cv2.dilate(fd,np.ones((3,3),np.uint8))>0,np.clip(al*1.25-.45,0,1),al);a[...,1]=np.where(bord,np.minimum(g,(r+b)/2),np.minimum(g,mx+40));z=np.dstack([a,al*255])
    S=np.zeros((max(H)*K,W*6*K,4),np.float32)
    for i in range(6):
        c=z[Y0[i]-1:BAS+1,X[i]-2:X[i]-2+W];j=JOINT[i];t=c[:j+1].copy()
        if OTE[i]:
            n=OTE[i];m=(38+j-n)//2+6;f=10;k=np.linspace(0,1,2*f)[:,None,None];h=t[:m-f];u=t[m-f:m+f]*(1-k)+t[m-f+n:m+f+n]*k;t=np.vstack([h,u,t[m+f+n:]])
        o=np.vstack([t,c[len(c)-PIED[i]-1:]])[:H[i]+2];o=cv2.resize(o,(W*K,o.shape[0]*K),interpolation=cv2.INTER_LANCZOS4)[-min(H[i]*K,max(H)*K):] if 0 else cv2.resize(o[:H[i]],(W*K,H[i]*K),interpolation=cv2.INTER_LANCZOS4)
        S[-H[i]*K:,i*W*K:(i+1)*W*K]=np.clip(o,0,255)
    p=os.path.join(D,f'../../img/renc/arene-marches-{dec}.webp');cv2.imwrite(p,S.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88]);print(p,S.shape,H,os.path.getsize(p))
if __name__=='__main__':marches(sys.argv[1],os.path.join(D,sys.argv[2]))
