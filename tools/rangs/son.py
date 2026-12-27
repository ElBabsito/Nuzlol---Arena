# fil d'or (27/12) : fil = le filet brûle et s'écrit (1,7 s) ; fil-rang = il touche un médaillon. Matière : feu et vent du jeu + graves de synthèse
import numpy as np,subprocess,os,sys
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');O=sys.argv[1] if len(sys.argv)>1 else D;sr=44100;rng=np.random.default_rng(11)
load=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',D+f+'.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
bp=lambda x,a,b,n=2:sosfilt(butter(n,[a,b],'band',fs=sr,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,'low',fs=sr,output='sos'),x)
def salle(o,k,d=1.5,dec=3.4):
    n=int(d*sr);ir=np.exp(-np.arange(n)/sr*dec)[:,None]*rng.normal(size=(n,2));ir/=np.sqrt((ir**2).sum(0));N=len(o)
    return o+k*np.stack([bp(fftconvolve(o[:,c],ir[:,c])[:N],140,2600) for c in(0,1)],1)
def ecrit(o,f,pk):
    o=np.tanh(o);o*=pk/np.abs(o).max();subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','128k',f'{O}/{f}.mp3'],input=o.astype(np.float32).tobytes(),check=True)
# --- fil
B=1.95;L=3.5;N=int(L*sr);t=np.arange(N)/sr;o=np.zeros((N,2))
env=np.clip(t/.22,0,1)**1.4*np.where(t<B,.55+.45*t/B,np.exp(-(t-B)*5))
feu=load('feu');feu=np.resize(feu,N*2);feu/=np.abs(feu).max()
vent=np.resize(load('vent'),N*2);vent/=np.abs(vent).max()
for c in(0,1):
    o[:,c]+=bp(feu[c*20000:][:N],250,3400)*env*2.6              # braise qui court
    o[:,c]+=bp(vent[c*9000:][:N],180,900)*env**1.5*.9            # souffle chaud
# plume : traits qui se croisent, doux, de gauche à droite
ru=rng.normal(size=N);tr=np.zeros(N);k=0;x=.10
while x<B-.08:
    d=rng.uniform(.10,.17);i=int(x*sr);n=int(d*sr);u=np.linspace(0,1,n);tr[i:i+n]+=np.sin(np.pi*u)**1.3*rng.uniform(.6,1);x+=d*rng.uniform(.8,1.02);k+=1
pl=bp(ru,900,2600)*tr;pan=np.clip(t/B,0,1)
o[:,0]+=pl*.34*(1-.6*pan);o[:,1]+=pl*.34*(.4+.6*pan)
# corde grave qui se tend
w=np.where(t<B,(t/B)**1.6,np.exp(-(t-B)*1.9))
for f,g in((110.,.17),(146.8,.15),(220.3,.09),(440.6,.022),(661.,.013)):
    for c in(0,1):o[:,c]+=g*w*np.sin(2*np.pi*f*(1+(.0016 if c else -.0016))*t+.7*c+.12*np.sin(2*np.pi*5.1*t))
# le noeud : petit coup mat et doux
i=int(B*sr);u=t[:N-i]
for f,g,d in((146.8,.42,3.2),(293.7,.14,5),(97.,.4,9)):o[i:]+=(g*np.sin(2*np.pi*f*u)*np.exp(-u*d)*np.minimum(1,u*300))[:,None]
o=salle(o,.3);o*=np.clip((L-t)/.8,0,1)[:,None];ecrit(o,'fil',.62)
# --- fil-rang
L=4.;N=int(L*sr);t=np.arange(N)/sr;o=np.zeros((N,2))
fg=load('forge');idx=np.arange(0,len(fg)-1,.5);fg=np.interp(idx,np.arange(len(fg)),fg);p=np.abs(fg);q=int(1.1*sr)+np.argmax(p[int(1.1*sr):int(1.7*sr)]>.25*p.max());fg=fg[max(0,q-200):];e=np.convolve(np.abs(bp(fg,800,3000)),np.ones(400)/400)[:int(.6*sr)];j=int(np.argmax(e[1200:]-e[:-1200]));fg=lp(fg[j:],1900)[:N];fg=fg/np.abs(fg).max();o[:len(fg)]+=(fg*.42)[:,None]
for f,g,d in((73.4,.7,1.5),(110.,.42,1.4),(146.8,.42,1.2),(220.3,.22,1.5),(293.7,.12,2.),(398.,.05,2.6)):
    for c in(0,1):o[:,c]+=g*np.sin(2*np.pi*f*(1+(.0013 if c else -.0013))*t+c)*np.exp(-t*d)*np.minimum(1,t*180)
for c in(0,1):o[:,c]+=bp(feu[30000+c*7000:][:N],300,3000)*np.exp(-t*2.6)*1.5+bp(vent[c*5000:][:N],200,1400)*np.exp(-t*4)*1.1
o=salle(o,.32,2.,2.4);o*=np.clip((L-t)/1.2,0,1)[:,None];ecrit(o,'fil-rang',.74)
