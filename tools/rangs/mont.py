import cv2,numpy as np
im=cv2.imread('/mnt/user-data/uploads/a0757a58-image.jpg');f=im.astype(np.float32);bg=np.median(f.reshape(-1,3),0);d=f-bg
fg=((d[...,2]>12)|(d.max(2)>26)).astype(np.uint8);fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));fg=cv2.dilate(fg,np.ones((3,3),np.uint8))
yy,xx=np.mgrid[:1024,:1024]
# crête du 4e : arc doré et plumes
r=np.hypot(xx-340,yy-692);c=fg*((r>93)&(yy<699)&(yy>515)&(xx>160)&(xx<520)).astype(np.uint8);c|=fg*((abs(xx-340)<17)&(yy>570)&(yy<622)).astype(np.uint8)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);h=hsv[...,0].astype(int);red=((h<9)|(h>165))&(hsv[...,1]>70);red=cv2.medianBlur(red.astype(np.uint8)*255,3)>0
v=hsv.copy();v[...,0]=np.where(red,137+((h+90)%180-90)//2,h).astype(np.uint8);v[...,1]=np.where(red,(hsv[...,1]*.80).astype(np.uint8),hsv[...,1]);v[...,2]=np.where(red,np.clip(hsv[...,2]*.92,0,255).astype(np.uint8),hsv[...,2]);cr=cv2.cvtColor(v,cv2.COLOR_HSV2BGR).astype(np.float32)
out=f.copy();out[505:650,630:770]=bg
A=cv2.GaussianBlur(c.astype(np.float32),(0,0),.7);dx,dy=357,-14;M=np.float32([[1,0,dx],[0,1,dy]])
Ac=cv2.warpAffine(A,M,(1024,1024))[...,None];Cc=cv2.warpAffine(cr,M,(1024,1024));out=out*(1-Ac)+Cc*Ac
# casque 5 devant, sans son plumet
pur=(h>125)&(h<160)&(hsv[...,1]>60)&(yy<660)
m=fg*((yy>592)&(xx>560)&(xx<830)&~pur).astype(np.uint8);k=~((yy<628)&(abs(xx-697)>24));m=m*k.astype(np.uint8)
Am=cv2.GaussianBlur(m.astype(np.float32),(0,0),.7)[...,None];out=out*(1-Am)+f*Am
cv2.imwrite('image a joindre - casques.png',out.clip(0,255).astype(np.uint8));cv2.imwrite('v.png',out[500:920,150:870].clip(0,255).astype(np.uint8))
