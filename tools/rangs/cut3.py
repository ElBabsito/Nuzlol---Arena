import cv2,numpy as np
J=[('image a joindre - casques.png',{'cas4':(160,519,518,912),'cas5':(520,880,505,912)}),('/mnt/user-data/uploads/586dda6a-image.jpg',{'cas1':(60,455,190,680),'cas2':(455,890,190,640),'cas3':(890,1290,100,640)})]
for src,T in J:
  im=cv2.imread(src).astype(np.float32);bg=np.median(im.reshape(-1,3),0);d=im-bg
  for n,(x0,x1,y0,y1) in T.items():
    I=im[y0:y1,x0:x1];D=d[y0:y1,x0:x1];m=((D[...,2]>10)|(D.max(2)>24)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    k,l,s,_=cv2.connectedComponentsWithStats(m);m=(l==1+s[1:,4].argmax()).astype(np.uint8)
    k,l,s,_=cv2.connectedComponentsWithStats(1-m)
    for j in range(1,k):
        if s[j,4]<400:m[l==j]=1
    A=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),.9)-.4)/.55,0,1);ys,xs=np.where(m>0);q=max(np.ptp(xs),np.ptp(ys))*1.03;cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2;z=256/q
    o=cv2.warpAffine(cv2.GaussianBlur(np.dstack([I*A[...,None],A*255]),(0,0),.5),np.float32([[z,0,128-cx*z],[0,z,128-cy*z]]),(256,256),flags=cv2.INTER_LINEAR);a=o[...,3:].clip(0,255);cv2.imwrite(f'ic2/{n}.png',np.dstack([np.clip(o[...,:3]/np.maximum(a/255,1e-3),0,255),a]).astype(np.uint8));print(n,q)
