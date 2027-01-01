# marchand : enlève la lanterne de droite (demande du 01/01) en reprenant le ciel et les monts du mentor, même décor au pixel près. python3 lanterne.py terre -> src/NOM.png
import sys,os,cv2,numpy as np
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(H));N=sys.argv[1]
I=cv2.imread(f'{H}/src/{N}-gemini.jpg').astype(np.float32);I=cv2.resize(I,(1344,756),interpolation=cv2.INTER_AREA) if I.shape[1]!=1344 else I
D=cv2.imread(f'{R}/img/renc/mentor-{N}.webp').astype(np.float32);S=4
Z=np.array([[905,52],[1215,52],[1215,590],[1196,584],[1073,499],[1000,499],[1000,300],[960,270]],np.float32)
m=np.zeros((756*S,1344*S),np.uint8);cv2.fillPoly(m,[(Z*S).astype(np.int32)],255);m=cv2.resize(m,(1344,756),interpolation=cv2.INTER_AREA).astype(np.float32)/255
d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5);yy,xx=np.mgrid[0:756,0:1344]
doux=np.clip(d/26,0,1);doux=doux*doux*(3-2*doux)
# le long du comptoir : bord net ; ailleurs : fondu
lig=np.where(xx<1073,499,499+(xx-1073)*.69);pres=(lig-yy<30)&(xx>1000)&(xx<1196);cote=np.minimum(np.clip((1215-xx)/26,0,1),np.clip((xx-1000)/26,0,1));a=np.where(pres,m*cote,doux)
O=I*(1-a[...,None])+D*a[...,None];cv2.imwrite(f'{H}/src/{N}.png',np.clip(O,0,255).astype(np.uint8))
