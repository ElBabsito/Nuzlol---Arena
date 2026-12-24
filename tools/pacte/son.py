import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;N=int(3.1*sr);t=np.arange(N)/sr;I=.95;rng=np.random.default_rng(4)
def load(f,rate=1.):
    r=subprocess.run(['ffmpeg','-loglevel','error','-i',f'../../snd/{f}.mp3','-af',f'asetrate=44100*{rate},aresample=44100','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).copy()
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,'low',fs=sr,output='sos'),x)
o=np.zeros((N,2))
# souffle de flamme qui monte (vrai feu + vent du jeu), des deux mains vers le centre
env=np.where(t<I,(t/I)**2.2,np.exp(-(t-I)*9))
v=load('vent',1.25);v=np.resize(v,N);f=np.resize(load('feu'),N)
v/=np.abs(v).max();f/=np.abs(f).max()
w=(bp(v,250,2600)*1.6+f*.5)*env;pan=np.clip(t/I,0,1)
w2=(bp(np.roll(v,9000),180,1500)*1.6+np.roll(f,30000)*.5)*env
o[:,0]+=w*(1-.5*pan)+w2*.5*pan;o[:,1]+=w2*(1-.5*pan)+w*.5*pan
# coup : enclume grave (celle du jeu) + basse sourde
def add(x,at,g):
    k=int(at*sr);x=x[:N-k];o[k:k+len(x)]+=(x*g)[:,None]
fo=load('forge',.52);fo/=np.abs(fo).max();add(lp(fo,2200),I,.75)
b=np.arange(int(1.5*sr))/sr;add(np.sin(2*np.pi*(44*b+38*(1-np.exp(-b*14))/14))*np.exp(-b*3.4)*np.minimum(1,b*400),I,.95)
# salle de pierre
ir=np.exp(-np.arange(int(1.4*sr))/sr*4.2)[:,None]*rng.normal(size=(int(1.4*sr),2));ir=np.stack([lp(ir[:,c],2600) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
o+=.30*np.stack([fftconvolve(o[:,c],ir[:,c])[:N] for c in(0,1)],1)
o*=np.minimum(1,(3.1-t)/.6)[:,None];o=np.tanh(o*1.1);o*=.8/np.abs(o).max()
p=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','128k','../../snd/pacte.mp3'],input=o.astype(np.float32).tobytes())
for a in np.arange(0,3,.25):print(round(a,2),round(20*np.log10(np.sqrt((o[int(a*sr):int((a+.25)*sr)]**2).mean())+1e-6),1),end=' | ')
