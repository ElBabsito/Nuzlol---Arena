# snd/mentor.mp3 : souffle qui monte, puis un bol chantant grave (impact à 1,25 s, calé sur l'étoile qui touche la carte)
import numpy as np,subprocess,os
from scipy.signal import butter,sosfilt,fftconvolve
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');sr=44100;I=1.25;L=4.2;N=int(L*sr);t=np.arange(N)/sr;rng=np.random.default_rng(7)
load=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',D+f+'.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
v=np.resize(load('vent'),N);v/=np.abs(v).max();env=np.where(t<I,(t/I)**2,np.exp(-(t-I)*7))
o=np.stack([bp(v,300,2400)*env,bp(np.roll(v,7000),300,2400)*env],1)*1.1
def bol(at,f,g,dec):
    k=int(at*sr);u=np.arange(N-k)/sr
    for r,a,d in ((1,1,1),(2.71,.5,1.7),(5.15,.22,3),(8.2,.08,5)):
        for c in (0,1):o[k:,c]+=g*a*np.sin(2*np.pi*f*r*(1+(.0011 if c else -.0011))*u+c)*np.exp(-u*dec*d)*np.minimum(1,u*260)
bol(I,174.6,.55,.95);bol(I,87.3,.4,1.3);bol(I+.16,261.6,.16,1.3)
n=int(1.6*sr);ir=np.exp(-np.arange(n)/sr*3.2)[:,None]*rng.normal(size=(n,2));ir/=np.sqrt((ir**2).sum(0));wet=np.stack([bp(fftconvolve(o[:,c],ir[:,c])[:N],120,3000) for c in (0,1)],1)
o=o+.28*wet;o*=np.minimum(1,(L-t)/1.1)[:,None];o=np.tanh(o);o*=.72/np.abs(o).max()
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','128k',D+'mentor.mp3'],input=o.astype(np.float32).tobytes(),check=True)
