import numpy as np,subprocess
SR=44100;D=13.2;N=int(SR*D);rng=np.random.default_rng(5);out=np.zeros((N,2))
def ld(f):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f'/home/claude/nuzlol---arena/snd/{f}.mp3','-f','f32le','-ac','2','-ar','44100','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
def put(x,t,v=1,pan=0):
    if x.ndim==1:x=np.stack([x*(1-max(0,pan)*.6),x*(1+min(0,pan)*.6)],1)
    i=int(t*SR);x=x[:max(0,N-i)];out[i:i+len(x)]+=x*v
def ring(fs,ds,L,seed=0):
    t=np.arange(int(L*SR))/SR;return sum(a*np.sin(2*np.pi*f*t+k)*np.exp(-t*d) for k,(f,a,d) in enumerate(zip(fs,[1,.6,.45,.3,.2],ds)))
def bp(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);return np.fft.irfft(X,len(x))
def bruit(L,lo,hi,d):
    n=int(L*SR);x=bp(rng.standard_normal(n),lo,hi);return x/abs(x).max()*np.exp(-np.arange(n)/SR*d)
def metal(p=1):
    x=ring([1870*p,2960*p,4410*p,5230*p],[13,17,22,30],.6)*.3;n=bruit(.6,900,5200,42)*.8;return x+n
bois=lambda:ring([172,298,455],[34,42,55],.35)*.6+bruit(.35,200,1500,60)*.7
def corde():
    t=np.arange(int(.5*SR))/SR;return np.sin(2*np.pi*196*t*(1+.01*np.exp(-t*20)))*np.exp(-t*11)*.4+np.sin(2*np.pi*392*t)*np.exp(-t*16)*.2
def chaine():
    x=np.zeros(int(.7*SR))
    for k in range(7):
        c=metal(1.5+rng.random()*.9)[:int(.12*SR)]*(.8-.08*k);i=int((.0+k*.052+rng.random()*.02)*SR);x[i:i+len(c)]+=c*np.linspace(1,0,len(c))
    return x*.6
def souffle(L,lo,hi):
    n=int(L*SR);x=bp(rng.standard_normal(n),lo,hi);return x/abs(x).max()*np.sin(np.pi*np.linspace(0,1,n))**1.6
# feu de la forge, plus présent quand il monte
f=ld('feu')[:N];t=np.arange(len(f))/SR;env=np.clip((t-1.25)/.6,0,1)*np.clip((11.45-t)/.4,0,1)
b=np.zeros(len(t))
for s,v in((3.3,.55),(5.2,.55),(7.1,.55),(9.0,.4),(10.05,1.1)):b+=v*(t>s)*np.exp(-np.maximum(0,t-s)*1.6)
put(f*(env*(.55+b*.8))[:,None],0)
tap=ld('tap');put(tap,.95,.6)
put(souffle(.6,90,700),1.0,.10)
put(bois(),3.3,.30,.4);put(corde(),3.34,.30,.4);put(souffle(.5,150,1500),3.3,.12)
put(bois(),5.2,.18,.4);put(chaine(),5.21,.30,.7);put(souffle(.5,150,1500),5.2,.12)
put(chaine()[:int(.3*SR)],5.0+7.1-5.0,.10,.7)
put(metal(.9),7.1,.34,-.5);put(bois(),7.1,.16,-.5);put(souffle(.5,150,1500),7.1,.12)
put(tap,9.0,.6);put(souffle(.62,250,2600),9.03,.16);put(metal(.62),9.6,.22);put(souffle(.24,300,3000),9.86,.24)
g=ld('forge')[int(.045*SR):];g=g[:int(.33*SR)];L=int(1.6*SR);ta=np.arange(L)/SR
put(g*np.minimum(1,(len(g)-np.arange(len(g)))/2500)[:,None],10.05,1.0)
put(ring([521,1312,2140,3370,4720],[3.2,4.5,6.5,9,13],1.6)*.2,10.05,1);put(np.sin(2*np.pi*62*ta*(1+.5*np.exp(-ta*30)))*np.exp(-ta*9),10.05,.5);put(bruit(.9,2500,9000,6),10.07,.12)
put(souffle(.7,90,900),11.0,.12)
m=abs(out).max();print('crête',m);out*=min(1,.89/m)
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ac','2','-ar','44100','-i','-','son.wav'],input=out.astype('f4').tobytes())
