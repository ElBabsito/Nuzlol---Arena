# le sommet : découpe le pic principal (le soleil se lève derrière) et fabrique l'aube provisoire à partir de montagne-v1. python3 aube.py -> img/renc/sommet-pic.webp (pic de nuit, détouré), sommet-aube.webp, sommet-aube-pic.webp
# repère : les 1000 premières lignes de montagne-v1 (1890 de large, 2,5 px par unité de MIMG)
import cv2,numpy as np,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));O=R+'/img/renc/'
I=cv2.imread(R+'/img/montagne-v1.webp')[:1000];h,w=I.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
G=[(0,960),(90,930),(250,965),(300,955),(480,780),(610,715),(745,660),(800,630),(900,500),(905,470),(1010,420),(1090,330),(1145,292),(1215,370),(1260,435),(1350,460),(1420,570),(1500,680),(1620,715),(1690,830),(1890,960)]
M=np.zeros((h,w),np.uint8);cv2.fillPoly(M,[np.array(G+[(w,h),(0,h)],np.int32)],1)
b=61;K=np.ones((b,b),np.uint8);g=np.full((h,w),cv2.GC_PR_BGD,np.uint8);g[cv2.dilate(M,K)==0]=cv2.GC_BGD;g[M>0]=cv2.GC_PR_FGD;g[cv2.erode(M,K)>0]=cv2.GC_FGD
cv2.grabCut(I,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);A=((g==1)|(g==3)).astype(np.uint8)
n,L,s,_=cv2.connectedComponentsWithStats(A);A=(L==1+np.argmax(s[1:,4])).astype(np.uint8);n,L,s,_=cv2.connectedComponentsWithStats(1-A);A[(L!=L[5,5])]=1
A=cv2.morphologyEx(A,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));A=cv2.GaussianBlur(cv2.erode(A,np.ones((3,3))).astype(np.float32),(0,0),1.1)
cv2.imwrite('/tmp/s/mask.png',(A*255).astype(np.uint8))
def sortie(B,a,f):cv2.imwrite(O+f,np.dstack([np.clip(B,0,255),a*255]).astype(np.uint8) if a is not None else np.clip(B,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
sortie(I,A,'sommet-pic.webp')
# aube : ciel
F=I.astype(np.float32)/255;y=yy/2.5;st=[(0,(92,52,46)),(70,(120,74,92)),(125,(128,112,178)),(165,(120,150,226)),(205,(150,196,248)),(260,(176,208,246)),(400,(150,160,206))]
C=np.dstack([np.interp(y,[a for a,_ in st],[c[i] for _,c in st]) for i in range(3)])/255
d=np.hypot((xx/2.5-458)*.8,(y-120)*1.25);gl=np.exp(-(d/125)**2)[...,None];C=C+(np.array([150,214,255])/255-C)*.75*gl
l=F.mean(2,keepdims=True);flou=cv2.GaussianBlur(F,(0,0),60).mean(2,keepdims=True);moon=np.clip(1-np.hypot(xx/2.5-121,y-99)/75,0,1)[...,None]
# nuages et monts lointains : gardent leur dessin, teintés ; les étoiles et la lune s'effacent
det=np.clip((cv2.GaussianBlur(F,(0,0),3).mean(2,keepdims=True)-.13)*1.9,0,1)*np.clip((y-60)/70,0,1)[...,None]*(1-np.clip(moon*3,0,1));ciel=C*(1+.25*det)+.10*det*np.array([.75,.85,1])
far=np.zeros((h,w),np.uint8);cv2.fillPoly(far,[np.array([(0,700),(100,645),(260,690),(420,570),(490,535),(600,590),(780,660),(780,1000),(0,1000)],np.int32)],1);cv2.fillPoly(far,[np.array([(1560,690),(1630,650),(1700,660),(1790,645),(1890,690),(1890,1000),(1560,1000)],np.int32)],1);fa=cv2.GaussianBlur(far.astype(np.float32),(0,0),2)[...,None]
mont=np.array([.56,.50,.60])*(.62+1.35*l)+np.array([.10,.14,.24])*np.clip((y-250)/120,0,1)[...,None];ciel=ciel*(1-fa)+mont*fa
# pic à contre-jour : ombres mauves, neige rose, liseré d'or sur les arêtes
neige=np.clip((l-.30)/.35,0,1);pic=l*np.array([1.02,.92,1.08])*1.16+.03;pic=pic*(1-neige)+neige*(l*np.array([1.06,1.06,1.30])+np.array([.03,.03,.06]))
dist=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5);rim=(np.exp(-dist/7)+.5*np.exp(-dist/32))[...,None]*np.exp(-(np.hypot(xx/2.5-458,(y-120)*.9)/165)**2)[...,None];pic=pic+rim*np.array([.36,.68,1.0])*.9
pic=pic+np.exp(-((np.hypot(xx/2.5-458,y-120))/110)**2)[...,None]*np.array([.03,.08,.14])
U=ciel*(1-A[...,None])+pic*A[...,None];sortie(U*255,None,'sommet-aube.webp');sortie(pic*255,A,'sommet-aube-pic.webp')
cv2.imwrite('/tmp/s/aube.jpg',cv2.resize(np.clip(U*255,0,255).astype(np.uint8),(1344,711)));cv2.imwrite('/tmp/s/mask.jpg',cv2.resize((I*(.25+.75*A[...,None])).astype(np.uint8)+((1-A[...,None])*np.array([120,0,120])).astype(np.uint8),(1344,711)))
