# snd/ar-v.mp3 (victoire : la herse se lève), ar-t.mp3 (1re place : elle s'ouvre d'un coup, vague d'or), ar-d.mp3 (défaite : elle se lève un peu puis retombe, choc à 1,15 s)
import numpy as np,subprocess,os
from scipy.signal import butter,sosfilt,fftconvolve
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');sr=44100;rng=np.random.default_rng(11)
load=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',D+f+'.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
class P:
    def __init__(s,L):s.L=L;s.N=int(L*sr);s.o=np.zeros((s.N,2))
    def add(s,at,x,g=1,pan=0):
        k=int(at*sr);x=x[:max(0,s.N-k)]
        s.o[k:k+len(x),0]+=x*g*(1-max(0,pan));s.o[k:k+len(x),1]+=x*g*(1+min(0,pan))
    def cran(s,at,g):# un cran de chaîne : choc de fer court, un peu grave
        n=int(.16*sr);u=np.arange(n)/sr;f=rng.uniform(210,290);x=bp(rng.normal(size=n),900,3200)*np.exp(-u*75)*.8
        for r,a,d in ((1,.5,26),(2.76,.34,34),(4.1,.16,48)):x+=a*np.sin(2*np.pi*f*r*u+rng.uniform(0,6))*np.exp(-u*d)
        s.add(at,x,g,rng.uniform(-.3,.3))
    def gronde(s,a,b,g):
        n=int((b-a)*sr);u=np.linspace(0,1,n);s.add(a,bp(rng.normal(size=n),55,190)*np.sin(np.pi*np.minimum(1,u*1.02))**.6,g)
    def bol(s,at,f,g,dec):
        u=np.arange(s.N-int(at*sr))/sr
        for r,a,d in ((1,1,1),(2.0,.35,1.3),(2.71,.3,1.8),(5.15,.12,3)):s.add(at,np.sin(2*np.pi*f*r*u)*np.exp(-u*dec*d)*np.minimum(1,u*200),g*a)
    def boum(s,at,f,g,d=5):
        n=int(1.2*sr);u=np.arange(n)/sr;s.add(at,np.sin(2*np.pi*(f*u+f*.9/18*(1-np.exp(-18*u))))*np.exp(-u*d),g)
    def fin(s,nom,rev=.22,pk=.7):
        n=int(1.3*sr);ir=np.exp(-np.arange(n)/sr*4)[:,None]*rng.normal(size=(n,2));ir/=np.sqrt((ir**2).sum(0));w=np.stack([bp(fftconvolve(s.o[:,c],ir[:,c])[:s.N],120,2600) for c in (0,1)],1)
        o=s.o+rev*w;o*=np.minimum(1,(s.L-np.arange(s.N)/sr)/.5)[:,None];o=np.tanh(o*1.1);o*=pk/np.abs(o).max()
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','128k',D+nom+'.mp3'],input=o.astype(np.float32).tobytes(),check=True)
v=load('vent');v=np.resize(v/np.abs(v).max(),sr*4)
a=P(2.4);a.gronde(.1,1.35,1.5)
for i in range(9):a.cran(.18+i*.115,.26+.02*i)
a.cran(1.24,.6);a.boum(1.24,78,.45,8);u=np.arange(sr*2)/sr;a.add(.3,bp(v[:sr*2],250,1500)*np.minimum(1,u/1.0)**2*np.exp(-np.maximum(0,u-1)*4),.7);a.bol(1.1,196,.2,1.6);a.bol(1.18,294,.12,1.8);a.fin('ar-v',pk=.55)
a=P(3.4);a.gronde(.05,.6,1.6)
for i in range(6):a.cran(.1+i*.07,.3)
a.cran(.56,.7);a.boum(.58,62,1.0,3.6);n=sr*2;u=np.arange(n)/sr;a.add(.12,bp(v[:n],250,2600)*np.where(u<.48,(u/.48)**2,np.exp(-(u-.48)*2.6)),1.5)
for f,g,t in ((98,.4,.58),(196,.36,.58),(294,.24,.64),(392,.2,.72),(588,.1,.82)):a.bol(t,f,g,1.1)
a.fin('ar-t',.32,.72)
a=P(2.8);a.gronde(.05,.8,1.3)
for i in range(6):a.cran(.12+i*.12,.28)
a.cran(.86,.18);a.cran(.95,.14);f=load('forge');f=f/np.abs(f).max();x=np.interp(np.arange(0,len(f)*1.7)/1.7,np.arange(len(f)),f)
a.add(1.15,x,.75);a.boum(1.15,48,1.25,4.2);n=int(.5*sr);u=np.arange(n)/sr;a.add(1.15,bp(rng.normal(size=n),120,1400)*np.exp(-u*13),1.1)
for t,g in ((1.23,.3),(1.31,.2),(1.42,.12)):a.cran(t,g)
for _ in range(16):a.add(1.25+rng.random()**1.6*.8,bp(rng.normal(size=1800),500,2600)*np.exp(-np.arange(1800)/300),rng.uniform(.04,.16),rng.uniform(-.7,.7))
a.fin('ar-d',.26,.75)
