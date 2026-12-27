import cv2,numpy as np
im=cv2.imread('/mnt/user-data/uploads/d36bb5cc-image.jpg').astype(np.float32);print(im.shape)
H,W=im.shape[:2];s=W/1024
N=['couronne','evolution','sac','sac-ouvert','rang1','rang2','rang3','rang4','rang5']
bg=cv2.GaussianBlur(cv2.resize(np.median(im.reshape(-1,3),0)[None,None],(W,H)),(1,1),0);print(bg[0,0])
d=im-bg
# contour et matière = plus de rouge que le fond ; gemmes = très bleues/claires
warm=(d[...,2]-0.55*np.abs(d[...,0]))
sol=((d[...,2]>14)&(im[...,2]>im[...,0]-4))|(d.max(2)>75)
sol=sol.astype(np.uint8)
for i,n in enumerate(N):
    x,y=i%3,i//3;a,b=int(x*W/3),int(y*H/3);c,e=int((x+1)*W/3),int((y+1)*H/3)
    I=im[b:e,a:c];D=d[b:e,a:c];m=(sol[b:e,a:c].copy() if n!='rang5' and n!='sac-ouvert' else ((D[...,2]>(78 if n=='rang5' else 26))|(D.max(2)>110)).astype(np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    inv=1-m;k,l,st,_=cv2.connectedComponentsWithStats(inv)
    for j in range(1,k):
        reg=l==j
        # trou : gardé transparent seulement s'il a la couleur du fond et une vraie taille
        if st[j,4]<60 or np.abs(D[reg]).mean()>9: m[reg]=1
    k,l,st,_=cv2.connectedComponentsWithStats(m)
    for j in range(1,k):
        if st[j,4]<150: m[l==j]=0
    A=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8);A=np.clip((A-.35)/.6,0,1)
    glow=n in('evolution','sac-ouvert','rang5')
    col=I.copy()
    if glow:
        g=np.clip((D.max(2)-6)/200,0,1);g=cv2.GaussianBlur(g,(0,0),1.2)
        h,w=g.shape;yy,xx=np.mgrid[:h,:w];edge=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy]);g*=np.clip(edge/14,0,1)
        gc=np.clip(cv2.GaussianBlur(np.clip(D,0,None),(0,0),2)/np.maximum(g,.02)[...,None],0,255)
        T=np.maximum(A,g);w1=(A/np.maximum(T,1e-3))[...,None];col=I*w1+gc*(1-w1);A2=T
    else:A2=A
    ys,xs=np.where(m>0);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();q=int(max(x1-x0,y1-y0)*1.08);cx,cy=(x0+x1)//2,(y0+y1)//2
    out=np.zeros((q,q,4),np.float32);R=np.dstack([col*A2[...,None],A2*255])
    for yy in range(q):
        sy=cy-q//2+yy
        if 0<=sy<R.shape[0]:
            sx=cx-q//2;u0=max(0,-sx);u1=min(q,R.shape[1]-sx);out[yy,u0:u1]=R[sy,sx+u0:sx+u1]
    o=cv2.resize(out,(256,256),interpolation=cv2.INTER_AREA if q>256 else cv2.INTER_CUBIC)
    al=np.clip(o[...,3:],0,255);rgb=np.clip(o[...,:3]/np.maximum(al/255,1e-3),0,255);cv2.imwrite(f'ic/{n}.png',np.dstack([rgb,al]).astype(np.uint8))
    print(n,q)
S=[]
for n in N:
    p=cv2.imread(f'ic/{n}.png',-1).astype(np.float32);a=p[...,3:]/255;S.append(np.vstack([p[...,:3]*a+np.array(c)*(1-a) for c in((200,200,200),(60,40,25))]))
cv2.imwrite('verif.png',np.hstack(S))
