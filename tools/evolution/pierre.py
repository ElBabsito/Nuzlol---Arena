# Détoure la pierre du cadre de Légende (image Gemini sur fond vert) -> img/renc/legende-pierre.webp
import numpy as np,os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));a=np.asarray(Image.open(D+'/src-pierre-gemini.jpg').convert('RGB')).astype(float)
r,g,b=a[...,0],a[...,1],a[...,2];v=g-np.maximum(r,b)                       # vert en trop
al=np.clip(1-(v-18)/(200-18),0,1);al[v<18]=1
m=np.maximum(al,.02)[...,None];c=np.clip((a-(1-m)*np.array([0,255,0]))/m,0,255)
c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2])+4)                # plus aucun reflet vert
al=np.where(al<.06,0,al);o=np.dstack([c,al*255]).astype('uint8');im=Image.fromarray(o)
x0,y0,x1,y1=im.getchannel('A').point(lambda q:255*(q>20)).getbbox();print('boîte',x0,y0,x1,y1)
cx=(x0+x1)/2;h=max(cx-x0,x1-cx)+4;im=im.crop((round(cx-h),y0-4,round(cx+h),y1+4));print(im.size)
im=im.resize((900,round(900*im.height/im.width)),Image.LANCZOS);im.save(D+'/../../img/renc/legende-pierre.webp',quality=92,method=6);print(im.size,os.path.getsize(D+'/../../img/renc/legende-pierre.webp'))
