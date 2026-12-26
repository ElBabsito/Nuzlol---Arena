# Flamme peinte du camp (26/12) : les deux flammes du pacte (img/renc/pacte-feu-neige.webp) recolorées en feu -> img/camp-feu-v1.webp (600 x 380, 2 cases de 300). À lancer depuis la racine du dépôt.
import numpy as np
from PIL import Image,ImageFilter
s=np.asarray(Image.open('img/renc/pacte-feu-neige.webp').convert('RGBA')).astype(float)
R=np.array([[0,.30,.08,.02],[.3,.72,.20,.04],[.55,.95,.46,.10],[.78,1,.72,.27],[1,1,.95,.70]])
out=np.zeros((380,600,4),np.uint8)
for i in range(2):
    t=s[:,i*300:(i+1)*300];a=t[...,3]/255;l=(t[...,:3].max(-1)/255)*a
    l=np.clip(l/np.percentile(l[a>.5],97),0,1)
    y=np.linspace(0,1,380)[:,None];l=np.clip(l**1.25*(.62+.5*y),0,1)
    for k in range(3): out[:,i*300:(i+1)*300,k]=np.interp(l,R[:,0],R[:,k+1])*255
    out[:,i*300:(i+1)*300,3]=np.clip(a*1.25*np.clip(l*3,0,1),0,1)*255
Image.fromarray(out).save('img/camp-feu-v1.webp',quality=92)
