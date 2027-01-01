# la chute : découpe les deux falaises de devant (les champions passent derrière). python3 devant.py terre|neige ; entrée src/NOM-gemini.jpg, sorties img/renc/chute-NOM.webp et chute-NOM-devant.webp
import cv2,numpy as np,sys,os
R=os.path.dirname(os.path.abspath(__file__));N=sys.argv[1];I=cv2.imread(f'{R}/src/{N}-gemini.jpg');I=cv2.resize(I,(1344,756),interpolation=cv2.INTER_AREA) if I.shape[1]!=1344 else I
G=[(108,0),(130,60),(155,115),(172,215),(203,292),(207,385),(228,405),(250,480),(268,520),(272,550),(330,565),(378,595),(392,680),(413,725),(413,775),(443,860),(445,912),(470,915),(515,965),(540,1060),(558,1140),(552,1200),(598,1330),(650,1355),(745,1400),(780,1530),(803,1590),(805,1645),(868,1700),(935,1890)]
D=[(1110,45),(1030,115),(900,178),(880,250),(835,370),(822,435),(785,470),(755,545),(700,600),(665,620),(660,640),(610,680),(590,715),(575,790),(550,880),(535,955),(500,990),(465,1090),(440,1125),(380,1135),(275,1180),(240,1270),(215,1390),(185,1440),(120,1480),(80,1560),(40,1665)]
S=4;M=np.zeros((756*S,1344*S),np.uint8);f=lambda P,x,y:[((a/2.5+x)*S,(b/2.5+y)*S) for a,b in P]
for P in(f(G,80,0)+[(0,760*S),(0,0)],f(D,900,90)+[(1350*S,760*S),(1350*S,90*S)]):cv2.fillPoly(M,[np.array(P,np.int32)],255)
M=cv2.resize(M,(1344,756),interpolation=cv2.INTER_AREA).astype(float)/255
L=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(float);B=cv2.medianBlur(I,31);B=cv2.cvtColor(B,cv2.COLOR_BGR2GRAY).astype(float)
hard=(M>.5).astype(np.uint8);band=cv2.dilate(hard,np.ones((9,9)))  # trait d'encre juste au bord
Z=np.zeros_like(M)
for x0,y0,x1,y1 in((180,136,264,232),(1078,238,1204,300),(1078,298,1150,412),(1002,464,1092,548),(312,508,358,556)):Z[y0:y1,x0:x1]=1
if N=='neige':Z[408:548,1028:1150]=1  # la neige a un deuxième arbre à droite
enc=np.clip((B-L-9)/14,0,1);A=np.maximum(M,np.maximum(enc*Z,enc*band*.95))
# arbre mort de droite (bois plus clair que son trait) : écart de couleur avec le fond, le long des branches
Q=np.zeros_like(hard);AR=[([(750,650),(740,570),(690,485)],34),([(690,485),(610,468),(545,430),(500,430)],20),([(520,400),(590,437)],14),([(610,475),(500,485),(450,515)],16),([(565,490),(515,530)],12),([(695,500),(685,430),(650,385)],16),([(690,430),(685,385)],12),([(715,525),(735,460),(760,415)],16),([(735,460),(733,400)],12),([(705,545),(630,550),(600,530)],16),([(630,550),(600,575),(550,570)],14),([(600,575),(585,597)],12)]
for P,t in AR:cv2.polylines(Q,[np.array(f(P,900,90),np.int32)//S],False,1,max(3,int(t/2.5)+3))
C=cv2.cvtColor(I,cv2.COLOR_BGR2LAB).astype(float);CB=cv2.cvtColor(cv2.medianBlur(I,41),cv2.COLOR_BGR2LAB).astype(float);A=np.maximum(A,np.clip((np.linalg.norm(C-CB,axis=2)-9)/9,0,1)*Q);QD=cv2.dilate(Q,np.ones((3,3)));A=np.where(QD>0,cv2.morphologyEx(A,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))),A)
if N=='neige':z=np.zeros_like(M);z[408:548,1028:1150]=1;c=cv2.morphologyEx(A,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));A=np.where(z>0,c,A)
# garder seulement ce qui touche la falaise
n,l=cv2.connectedComponents((A>.3).astype(np.uint8),connectivity=8);ok=np.unique(l[hard>0]);A=np.where(np.isin(l,ok[ok>0]),A,np.where(A>.3,0,A*(band>0)))
o=R+'/../../img/renc/chute-'+N;cv2.imwrite(o+'.webp',I,[cv2.IMWRITE_WEBP_QUALITY,90]);J=np.dstack([I,(A*255).astype(np.uint8)]);J[A<.01]=0;cv2.imwrite(o+'-devant.webp',J,[cv2.IMWRITE_WEBP_QUALITY,90])
if len(sys.argv)>2:v=np.zeros_like(I)+np.array([90,200,90],np.uint8);cv2.imwrite(sys.argv[2],(I*A[...,None]+v*(1-A[...,None])).astype(np.uint8))
