from PIL import Image
import numpy as np
a=np.asarray(Image.open('planche.jpg').convert('RGB')).astype(float)
# clous du carquois : effacés (ils restent plantés au mur), le cuir est recopié depuis le dessous
for cx,s in((309,1),(422,-1)):
    for y in range(431,458):
        for x in range(cx-14,cx+15):
            sy=y+27;a[y,x]=a[sy,x+s*2]
r,g,b=a[...,0],a[...,1],a[...,2];m=np.maximum(r,b)
al=1-np.clip((g-m-18)/(255-60),0,1);al=np.clip((al-.12)/.8,0,1)
c=a.copy();c[...,1]=np.minimum(g,m*1.0+ (g<=m)*0+ np.where(g>m,0,0));e=(al<1)&(al>0)
bg=np.array([0,255,0]);un=(a-bg*(1-al[...,None]))/np.maximum(al[...,None],.15);c=np.where(e[...,None],np.clip(un,0,255),c);c[...,1]=np.where(c[...,1]>np.maximum(c[...,0],c[...,2]),np.maximum(c[...,0],c[...,2]),c[...,1])
im=np.dstack([c,al*255]).clip(0,255).astype('uint8');I=Image.fromarray(im)
def crop(n,x0,y0,x1,y1):
    q=I.crop((x0,y0,x1,y1));bb=q.getchannel('A').point(lambda v:255*(v>20)).getbbox();q=q.crop(bb);q.save(n);print(n,x0+bb[0],y0+bb[1],q.size);return q
crop('p-carquois.png',250,270,480,720);crop('p-marteau.png',620,340,1200,640)
for i,x in enumerate((300,612,925)):
    q=np.asarray(crop(f'p-clou{i}.png',x,90,x+120,210)).astype(float);L=q[...,:3]@[.3,.59,.11];L=np.clip((L-95)*.62+70,0,190)
    q[...,:3]=np.dstack([L*1.0,L*.985,L*.97]);Image.fromarray(q.clip(0,255).astype('uint8')).resize((30,30),Image.LANCZOS).save(f'p-clou{i}.png')
S=Image.new('RGB',(1500,760),(74,47,28));x=20
for n,k in(('carquois',1.7),('marteau',1),('clou0',2),('clou1',2),('clou2',2)):
    q=Image.open(f'p-{n}.png');q=q.resize((int(q.width*k),int(q.height*k)));S.paste(q,(x,20 if 'clou' not in n else 400),q);x+=q.width+20 if 'marteau' not in n else -480
S.save('/tmp/w/cut.png')
