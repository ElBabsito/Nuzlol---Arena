# le sommet : relève le tracé exact du sentier peint entre deux games (chemin le moins coûteux le long du trait), pour que la lumière le suive. python3 sentier.py -> const SENT (10 points par game) sur la sortie, aperçu /tmp/s/trace.jpg
import cv2,numpy as np,re,os,json
from skimage.graph import route_through_array
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));I=cv2.imread(R+'/img/montagne-v1.webp');K=2.5
s=open(R+'/index.html').read();G=json.loads(re.search(r"cx:380,G:(\[\[.*?\]\])",s)[1]);B=cv2.GaussianBlur(I,(0,0),1.5)
L=cv2.cvtColor(B,cv2.COLOR_BGR2LAB).astype(np.float32);l=L[...,0]
e=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
noir=cv2.morphologyEx(l,cv2.MORPH_BLACKHAT,e(25));clair=cv2.GaussianBlur(l,(0,0),5)-cv2.GaussianBlur(l,(0,0),28);br=cv2.GaussianBlur(L[...,2],(0,0),5)
def pt(g):return G[g]
P=[]
for i in range(50):
    a,b=np.array(G[i])*K,np.array(G[i+1])*K;m=70;x0,y0=np.maximum(np.minimum(a,b)-m,0).astype(int);x1,y1=np.minimum((np.maximum(a,b)+m).astype(int),[I.shape[1],I.shape[0]]);sl=np.s_[y0:y1,x0:x1]
    if i>=31:v=np.clip(noir[sl]/38,0,1)   # neige : trait sombre
    else:v=np.clip((clair[sl]+(br[sl]-128)*1.1+2)/26,0,1)   # terre : bande claire et chaude
    yy,xx=np.mgrid[y0:y1,x0:x1];d=b-a;n=np.hypot(*d);hors=np.abs((xx-a[0])*d[1]-(yy-a[1])*d[0])/n
    c=.06+(1-v)**2*1.0+np.clip(hors/ (55 if i>=31 else 45),0,3)**2*.10
    q,_=route_through_array(c,(int(a[1])-y0,int(a[0])-x0),(int(b[1])-y0,int(b[0])-x0),fully_connected=True,geometric=True);q=np.array(q)[:,::-1]+[x0,y0];q=q.astype(float)
    k=np.ones(13)/13;z=np.vstack([np.repeat(q[:1],6,0),q,np.repeat(q[-1:],6,0)]);q=np.stack([np.convolve(z[:,j],k,'valid') for j in(0,1)],1)
    u=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];t=np.linspace(0,u[-1],11)[:-1];P+=[[np.interp(w,u,q[:,0])/K,np.interp(w,u,q[:,1])/K] for w in t]
P.append(G[50]);P=np.round(np.array(P),1);J=I.copy()
cv2.polylines(J,[(P*K).astype(np.int32)],False,(0,220,255),3)
for g in G:cv2.circle(J,(int(g[0]*K),int(g[1]*K)),7,(0,0,255),2)
cv2.imwrite('/tmp/s/t1.jpg',J[200:1200,500:1400]);cv2.imwrite('/tmp/s/t2.jpg',J[1100:2200,500:1400]);cv2.imwrite('/tmp/s/t3.jpg',J[2150:3360,500:1400])
print('const SENT='+json.dumps((P*10).round().astype(int).flatten().tolist()).replace(' ','')+';')
