# img/renc/arene-marches-<decor>.webp : les 6 marches de l'escalier, découpées dans l'image Gemini (fond vert), de la 6e place (gauche) à la 1re
# usage : python3 marches.py terre src/escalier.jpg   (même cadrage pour neige)
# Les colonnes de l'image sont trop hautes pour l'écran : on garde la dalle, le panneau et le pied, en coupant sur les joints des pierres.
import cv2,numpy as np,sys,os
D=os.path.dirname(os.path.abspath(__file__));K=2;W=168
X=[55,269,483,698,912,1125];Y0=[484,399,316,232,147,63];BAS=671
JOINT=[144,146,146,146,146,146]      # bas du panneau (depuis le haut de la marche)
PIED=[42,50,50,50,101,100]           # hauteur gardée en bas (1 ou 2 rangs)
OTE=[58,46,23,0,26,0]                # rangs de pixels retirés au milieu du panneau
T=5                                  # marge en haut (la neige dépasse de la dalle)
CH=12                                # la neige posée sur le pied remonte sur la pierre du dessus : recopiée
H=[T+JOINT[i]-OTE[i]+PIED[i] for i in range(6)]
def marches(dec,src):
    a=cv2.imread(src).astype(np.float32);assert a.shape[:2]==(756,1344),a.shape
    b,g,r=a[...,0],a[...,1],a[...,2];mx=np.maximum(r,b);al=1-np.clip((g-mx-55)/110,0,1);fd=(al<.99).astype(np.uint8);bord=cv2.dilate(fd,np.ones((7,7),np.uint8))>0;al=np.where(cv2.dilate(fd,np.ones((3,3),np.uint8))>0,np.clip(al*1.25-.45,0,1),al);a[...,1]=np.where(bord,np.minimum(g,(r+b)/2),np.minimum(g,mx+40));z=np.dstack([a,al*255])
    S=np.zeros((max(H)*K,W*6*K,4),np.float32)
    for i in range(6):
        c=z[Y0[i]-T:BAS+1,X[i]-2:X[i]-2+W];j=JOINT[i]+T;t=c[:j+1].copy()
        if OTE[i]:
            n=OTE[i];m=(T+38+j-n)//2+6;f=10;k=np.linspace(0,1,2*f)[:,None,None];h=t[:m-f];u=t[m-f:m+f]*(1-k)+t[m-f+n:m+f+n]*k;t=np.vstack([h,u,t[m+f+n:]])
        q=len(c)-PIED[i]-1;o=np.vstack([t[:H[i]-PIED[i]],c[q:q+PIED[i]]])
        if dec=='neige':  # neige du rebord du pied, par-dessus le joint
            y=H[i]-PIED[i];u=c[q-CH:q];w=np.clip((u[...,:3].min(2,keepdims=True)-118)/40,0,1)*(u[...,3:]/255);o[y-CH:y]=o[y-CH:y]*(1-w)+u*w
        o=cv2.resize(o,(W*K,H[i]*K),interpolation=cv2.INTER_LANCZOS4)
        S[-H[i]*K:,i*W*K:(i+1)*W*K]=np.clip(o,0,255)
    p=os.path.join(D,f'../../img/renc/arene-marches-{dec}.webp');cv2.imwrite(p,S.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88]);print(p,S.shape,H,os.path.getsize(p))
if __name__=='__main__':marches(sys.argv[1],os.path.join(D,sys.argv[2]))
