# Sons des cartes à retourner (21/12) : flip1 à flip6 = variations de card.mp3 ; shy3 = snd/shiny.mp3 (Enclume, retenu), shy1 Tonnerre et shy2 Cor de guerre écartés. Sortie dans /tmp.
import numpy as np,subprocess,os
from scipy.signal import butter,sosfilt,fftconvolve,resample
SR=44100;R=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../snd/');OUT='/tmp/';rng=np.random.default_rng(4)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+f+'.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def save(n,x,br='128k'):
    x=np.clip(x,-1,1);x=x if x.ndim==2 else np.stack([x,x],1)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a',br,OUT+n+'.mp3'],input=x.astype(np.float32).tobytes(),check=True)
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def pitch(x,r): return resample(x,int(len(x)/r))
def add(a,b,t,g=1.):
    i=int(t*SR);n=min(len(b),len(a)-i);a[i:i+n]+=g*b[:n]
rms=lambda x:np.sqrt((x**2).mean())
# --- retourner une carte : 6 variations du même froissement (cloth2)
c=load('card')[int(.09*SR):];c1=load('skin');c3=load('team')
ref=None
V=[(1.0,None,0,0),(.93,('low',5200),c3,.18),(1.07,None,c1,.14),(.97,('high',160),c1,.2),(1.12,('low',6500),c3,.12),(.88,('low',7000),c1,.1)]
for i,(p,f,l,g) in enumerate(V):
    x=pitch(c,p)
    if f: x=filt(x,f[1],f[0],1)
    y=np.zeros(int(.5*SR));add(y,x,0)
    if g: add(y,pitch(l,p*1.05)[int(.03*SR):],.01+.012*i,g)
    n=int(.06*SR);y[-n:]*=np.linspace(1,0,n);y[:60]*=np.linspace(0,1,60)
    if ref is None: ref=rms(y)*1.0
    y*=ref/rms(y);y/=max(1,np.abs(y).max()/.95);save(f'flip{i+1}',y);print('flip',i+1,'pic a',np.argmax(np.convolve(y**2,np.ones(400),'same'))/SR,'max',round(np.abs(y).max(),2))
# --- shiny : montée 0,9 s (la carte tremble) puis choc à 1,1 s, au milieu du retournement
N=int(4.4*SR);T=np.arange(N)/SR;H=1.1
def noise(n): return rng.standard_normal(n)
def verb(x,d=2.4,lp=2600,mix=.35):
    n=int(d*SR);t=np.arange(n)/SR;o=[]
    for _ in 'LR':
        ir=filt(noise(n),lp)*np.exp(-t*5.2/d);ir/=np.sqrt((ir**2).sum());o.append(x+mix*fftconvolve(x,ir)[:len(x)])
    return np.stack(o,1)
def boom(f0=110,f1=36,d=1.3,g=1.):
    t=np.arange(int(d*2*SR))/SR;f=f1+(f0-f1)*np.exp(-t*16);b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.4/d)
    b=np.tanh(b*2.2)*.8                      # un peu de grain pour l'entendre aussi sur de petits haut-parleurs
    k=filt(noise(len(t)),1400)*np.exp(-t*14);return g*(b+.9*k/np.abs(k).max()*.6)
up=np.clip(T/H,0,1)
def rumble(lo,pw=2.):
    r=filt(filt(noise(N),lo),35,'high');r/=np.abs(r).max();return r*np.where(T<H,up**pw,0)
def fin(n,m):
    f=int(.8*SR);m[-f:]*=np.linspace(1,0,f)[:,None]**1.5;m[:200]*=np.linspace(0,1,200)[:,None]
    m=np.tanh(m/np.abs(m).max()*1.5);m*=.9/np.abs(m).max();save(n,m,'160k');print(n,'pic a',np.argmax(np.convolve((m**2).sum(1),np.ones(2000),'same'))/SR,'rms',round(20*np.log10(rms(m)),1))
# 1 Tonnerre : grondement de montagne, choc, roulement qui s'éloigne
x=rumble(170,1.6)*.7;add(x,boom(120,34,1.5),H,1.15)
t=np.maximum(T-H,0);roll=filt(noise(N),420);roll/=np.abs(roll).max()
mod=np.interp(T,np.linspace(0,4.4,26),rng.uniform(.25,1,26));x+=np.where(T>H,roll*mod*np.exp(-t*1.25)*1.0,0)
cr=filt(noise(N),3200)*np.where(T>H,np.exp(-t*9),0);x+=.4*cr/np.abs(cr).max()
fin('shy1',verb(x,2.8,1500,.45))
# 2 Cor de guerre : cor grave qui enfle, puis accord ouvert sur le choc
def horn(f,a,b,sw,rel,g):
    y=np.zeros(N);env=np.clip((T-a)/sw,0,1)**1.4*np.where(T<b,1,np.exp(-(T-b)*rel))*(T>=a)
    for det in(-.004,0,.0035):
        vib=1+.0035*np.sin(2*np.pi*4.6*T+det*900)*np.clip((T-a)*1.2,0,1);ph=2*np.pi*np.cumsum(f*(1+det)*vib)/SR
        for h in range(1,15): y+=np.sin(h*ph+h*det*50)/h**1.05*np.exp(-h*(1.05-env*.8)*.42)
    return g*y*env/3
x=horn(73.4,0,H-.03,.95,9,.55)+horn(110,.3,H-.03,.7,9,.3)
for f,g in((73.4,.6),(110,.5),(146.8,.5),(220,.28)): x+=horn(f,H,H+1.3,.05,1.7,g)
x+=rumble(130)*.35;add(x,boom(105,36,1.2),H,1.5)
fin('shy2',verb(x,2.6,2400,.4))
# 3 Enclume : battements sourds, marteau grave (le vrai son de la Forge du jeu, ralenti), braises
an=load('forge');k=np.argmax(np.abs(an)>.15*np.abs(an).max());an=an[max(0,k-60):];an=an[:int(.57*SR)].copy();q=int(.3*SR);an[-q:]*=np.linspace(1,0,q)**1.5;an/=np.abs(an).max()  # un seul coup de marteau
x=rumble(120)*.45
for tb,g in((.02,.35),(.42,.5),(.74,.65)): add(x,boom(70,40,.28),tb,g)
add(x,filt(pitch(an,.5),3800),H,.85);add(x,filt(pitch(an,.75),5000),H,.3);add(x,boom(115,38,1.2),H,1.2)
em=filt(noise(N),[700,2600],'band')*np.where(T>H,np.exp(-t*2.2),0)*(rng.random(N)<.004);em=filt(em,2600);x+=.35*em/np.abs(em).max()
fin('shy3',verb(x,2.6,2200,.38))
