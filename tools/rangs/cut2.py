import cv2,numpy as np
im=cv2.imread('/mnt/user-data/uploads/b240a01a-image.jpg').astype(np.float32);H,W=im.shape[:2]
bg=np.median(im.reshape(-1,3),0);d=im-bg;print(im.shape,bg)
N='cas1 cas2 cas3 cas4 cas5 arbre sac0 sac1 med'.split();C={}
for i,n in enumerate(N):
    x,y=i%3,i//3;a,b,c,e=int(x*W/3),int(y*H/3),int((x+1)*W/3),int((y+1)*H/3);I=im[b:e,a:c];D=d[b:e,a:c]
    t=60 if n=='sac1' else 16
    m=((D[...,2]>t)|(D.max(2)>(110 if n=='sac1' else 34))).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    k,l,st,_=cv2.connectedComponentsWithStats(m)
    for j in range(1,k):
        if st[j,4]<30:m[l==j]=0
    yy,xx=np.mgrid[:m.shape[0],:m.shape[1]]
    if n=='cas5':m[(abs(xx-171)>73)&(yy>478-341)]=0;m[(abs(xx-171)>42)&(yy>527-341)]=0;m[yy>574-341]=0
    if n=='sac1':m[yy<139-20*np.sqrt(np.clip(1-((xx-171)/70)**2,0,1))]=0
    if n in('cas2','sac1'):m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((19,19) if n=='cas2' else (9,3),np.uint8))
    # contour sombre compris
    m=cv2.dilate(m,np.ones((3,3),np.uint8))
    k,l,st,_=cv2.connectedComponentsWithStats(1-m)
    for j in range(1,k):
        r=l==j;edge=st[j,0]==0 or st[j,1]==0 or st[j,0]+st[j,2]==m.shape[1] or st[j,1]+st[j,3]==m.shape[0]
        if not edge and n not in('cas1',): m[r]=1
    if n=='med':
        hu=cv2.convexHull(cv2.findNonZero(cv2.erode(m,np.ones((5,5),np.uint8))));m=cv2.fillConvexPoly(np.zeros_like(m),hu,1)
    A=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8);A=np.clip((A-.4)/.55,0,1);col=I
    ys,xs=np.where(m>0);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();C[n]=(np.dstack([col*A[...,None],A*255]),x0,x1,y0,y1);print(n,x1-x0,y1-y0)
def save(n,q,cx,cy,size=256):
    R=C[n][0];M=np.float32([[size/q,0,size/2-cx*size/q],[0,size/q,size/2-cy*size/q]])
    o=cv2.warpAffine(R,M,(size,size),flags=cv2.INTER_AREA if q>size else cv2.INTER_CUBIC);al=np.clip(o[...,3:],0,255);rgb=np.clip(o[...,:3]/np.maximum(al/255,1e-3),0,255);r=np.dstack([rgb,al]).astype(np.uint8);cv2.imwrite(f'ic2/{n}.png',r);return r
# même échelle pour les casques : centrés sur la calotte, crêtes comprises
for n in N:
    _,x0,x1,y0,y1=C[n];q=max(x1-x0,y1-y0)*1.05
    save(n,q,(x0+x1)/2,(y0+y1)/2)
q=C['sac0'];
for n in('sac0','sac1'):
    _,x0,x1,y0,y1=C[n];save(n,180,(x0+x1)/2,y1-86)
m=cv2.imread('ic2/med.png',-1);h=cv2.cvtColor(m[...,:3],cv2.COLOR_BGR2HSV).astype(np.float32);warm=((h[...,0]>5)&(h[...,0]<40)&(h[...,1]>40)).astype(np.float32);warm=cv2.GaussianBlur(warm,(0,0),.7)[...,None];g=h[...,2:]
for k,(t,f) in {'bronze':((.36,.56,.86),.92),'argent':((.98,.93,.88),.92),'or':(None,1)}.items():
    o=m.astype(np.float32)
    if t:o[...,:3]=o[...,:3]*(1-warm)+g*np.array(t)*f*warm
    cv2.imwrite(f'ic2/med-{k}.png',o.clip(0,255).astype(np.uint8))
S=[]
for n in N[:-1]+['med-bronze','med-argent','med-or']:
    p=cv2.imread(f'ic2/{n}.png',-1).astype(np.float32);a=p[...,3:]/255;S.append(np.vstack([p[...,:3]*a+np.array(c)*(1-a) for c in((200,200,200),(60,40,25))]))
cv2.imwrite('verif2.png',np.hstack(S).astype(np.uint8))
