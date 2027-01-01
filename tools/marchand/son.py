# snd/or.mp3 : quelques pièces posées sur le tissu de l'étal (tintement court, étouffé, sans écho de jeu vidéo)
import numpy as np,subprocess,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');sr=44100;L=1.5;N=int(L*sr);o=np.zeros((N,2));g=np.random.default_rng(11)
def piece(at,f,v,pan):
    k=int(at*sr);u=np.arange(N-k)/sr;s=0
    for r,a,d in((1,.55,34),(1.47,.8,42),(2.09,.5,55),(2.83,.3,75),(3.9,.14,110)):s=s+a*np.sin(2*np.pi*f*r*u+g.random()*6.3)*np.exp(-u*d)
    s=s*np.minimum(1,u*2500)+.5*np.sin(2*np.pi*150*u)*np.exp(-u*60);n=g.normal(size=len(u))*np.exp(-u*190)*.22;x=(s+n)*v;o[k:,0]+=x*(1-pan);o[k:,1]+=x*pan
for i,at in enumerate((.0,.085,.155,.25,.325,.43)):
    f=1900*(1+g.uniform(-.09,.12));piece(at,f,.5-.03*i,.42+g.uniform(-.06,.06));piece(at+.028+g.random()*.012,f*1.05,.17,.45)
from scipy.signal import butter,sosfilt
o=sosfilt(butter(2,7200,'low',fs=sr,output='sos'),o,axis=0);o*=np.minimum(1,(L-np.arange(N)/sr)/.3)[:,None];o*=.5/np.abs(o).max()
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','128k',D+'or.mp3'],input=o.astype(np.float32).tobytes(),check=True)
