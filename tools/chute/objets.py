# la chute : découpe la planche Gemini (fond magenta) : chute-corde (bande qui se répète), chute-bout (corde rompue), chute-noeud, chute-mousqueton. python3 objets.py [controle.png]
import cv2,numpy as np,os,sys
R=os.path.dirname(os.path.abspath(__file__));I=cv2.imread(R+'/src/objets-gemini.jpg').astype(float);I=cv2.resize(I,(1344,756)) if I.shape[1]!=1344 else I
b,g,r=I[...,0],I[...,1],I[...,2];m=np.minimum(r,b)-g;A=1-np.clip((m-40)/150,0,1)
# couleur débarrassée du magenta : C = (I - (1-A)*fond) / A, puis rouge et bleu ramenés près du vert sur les bords
F=np.array([255,0,255.]);C=np.where(A[...,None]>.05,(I-(1-A[...,None])*F)/np.maximum(A[...,None],.05),0).clip(0,255);t=np.maximum(0,np.minimum(C[...,2],C[...,0])-C[...,1]);C[...,0]-=t;C[...,2]-=t;C*=.86;A[A<.06]=0
P=np.dstack([C.clip(0,255),A*255]).astype(np.uint8);O=R+'/../../img/renc/chute-'
G=cv2.cvtColor(I.astype(np.uint8),cv2.COLOR_BGR2GRAY)[:,150:202].astype(float);G-=G.mean()
best=max(range(40,110),key=lambda d:np.corrcoef(G[:-d*3].ravel(),G[d*3:].ravel())[0,1] if d*3<700 else 0);best3=max(range(best*3-4,best*3+5),key=lambda d:np.corrcoef(G[:-d].ravel(),G[d:].ravel())[0,1]);per=best3/3
k=int(700//per);L=round(per*k);S=P[20:20+L,126:226].copy().astype(float);n=18;w=np.linspace(0,1,n)[:,None,None];S[-n:]=S[-n:]*(1-w)+P[20-n:20,126:226]*w
print('période',per,'tours',k,'bande',L)
q=.5;sv=lambda n,x:cv2.imwrite(O+n+'.webp',cv2.resize(x,None,fx=q,fy=q,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,92])
sv('corde',S.astype(np.uint8));sv('bout',P[0:508,349:549]);sv('noeud',P[228:648,1068:1240]);sv('mousqueton',P[112:648,645:953])
if len(sys.argv)>1:v=np.array([70,55,45.]);a=P[...,3:]/255.;cv2.imwrite(sys.argv[1],(P[...,:3]*a+v*(1-a)).astype(np.uint8))
