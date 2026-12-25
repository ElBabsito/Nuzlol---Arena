# bruitages d'essai (synthèse) + montage
import numpy as np,subprocess,json,os,sys
SR=44100;rg=np.random.default_rng(7);S='/home/claude/nuzlol---arena/snd/'
from numpy.fft import rfft,irfft,rfftfreq
def band(n,lo,hi):
    F=rfft(rg.standard_normal(n));f=rfftfreq(n,1/SR);F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);y=irfft(F,n);return y/np.abs(y).max()
def add(a,b,t,g=1):
    i=int(t*SR);n=min(len(b),len(a)-i)
    if n>0:a[i:i+n]+=b[:n]*g
def tick(f,d,br=.5):
    n=int(d*6*SR);t=np.arange(n)/SR;y=sum(np.sin(6.283*f*k*t+rg.random()*6)*np.exp(-t/d*(1+.4*i))/(1+i) for i,k in enumerate((1,2.32,3.71)));nz=band(n,1500,9000)*np.exp(-t/.004);return (y*.4+nz*br)
def crack(n,span):
    a=np.zeros(int(SR*1.0))
    for _ in range(n):add(a,tick(rg.uniform(1300,3400),rg.uniform(.006,.022),1),span*rg.random()**1.8,rg.uniform(.25,1))
    m=int(.12*SR);t=np.arange(m)/SR;add(a,band(m,120,900)*np.exp(-t/.025),0,1.1);return a
def verre():
    a=np.zeros(int(SR*2.6));m=int(.6*SR);t=np.arange(m)/SR;add(a,band(m,700,8000)*np.exp(-t/.07),0,1.3);add(a,np.sin(6.283*(62*t+18*np.exp(-t/.05)))*np.exp(-t/.13),0,1.2);add(a,band(m,150,900)*np.exp(-t/.06),0,1)
    for _ in range(70):add(a,tick(rg.uniform(1500,5200),rg.uniform(.012,.05),.4),.02+1.5*rg.random()**2.0,rg.uniform(.06,.3))
    for _ in range(26):add(a,tick(rg.uniform(1800,5600),rg.uniform(.01,.035),.6),.62+.55*rg.random(),rg.uniform(.08,.28))
    return a
def cendre():
    d=3.6;n=int(d*SR);t=np.arange(n)/SR;e=np.interp(t,[0,.35,1.6,2.6,3.6],[0,.5,1,.7,0]);a=band(n,250,2600)*e*.35*(1+.35*np.sin(6.283*.9*t))+band(n,3000,9000)*e*.13
    for _ in range(320):
        T=rg.random()*3.1;m=int(.012*SR);u=np.arange(m)/SR;add(a,band(m,1200,8000)*np.exp(-u/rg.uniform(.001,.004)),T,rg.uniform(.05,.4)*np.interp(T,[0,.4,2.4,3.1],[.3,1,.8,.1]))
    return a
def eteint():
    d=2.4;n=int(d*SR);t=np.arange(n)/SR;f=190*np.exp(-t/1.1)+48;ph=np.cumsum(f)/SR*6.283;e=np.minimum(1,t/.25)*np.exp(-t/.8);return (np.sin(ph)+.4*np.sin(2*ph))*e*.55+band(n,200,1500)*np.minimum(1,t/.3)*np.exp(-t/.6)*.5
def w(n,a,p):
    a=a/np.abs(a).max()*p;st=np.stack([a,np.roll(a,int(.0006*SR))],1);subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar','44100','-ac','2','-i','-',f'/tmp/ad/{n}.wav'],input=(st*32767).astype('<i2').tobytes(),check=True)
w('ad-c1',crack(9,.10),.55);w('ad-c2',crack(20,.24),.7);w('ad-b',verre(),.85);w('ad-d',cendre(),.6);w('ad-a',eteint(),.6)
def herse(f):
    a=np.zeros(int(SR*1.3));m=int(.5*SR);t=np.arange(m)/SR;add(a,np.sin(6.283*(58*t+9*np.exp(-t/.03)))*np.exp(-t/.09),0,1.3);add(a,band(m,90,600)*np.exp(-t/.05),0,1)
    for g,q in ((212,.30),(343,.24),(517,.2),(781,.14),(1130,.1),(1690,.06)):
        n=int(1.2*SR);u=np.arange(n)/SR;add(a,np.sin(6.283*g*f*u)*np.exp(-u/q),.002,.26)
    for k in range(9):add(a,tick(rg.uniform(700,1700),rg.uniform(.008,.02),.8),.05+.055*k+rg.uniform(-.012,.012),.5*.76**k)
    return a
# herse lente : le bruit de levée du jeu (ar-d) ralenti, puis le choc à 2,5 s
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',S+'ar-d.mp3','-filter_complex','[0:a]asplit[p][q];[p]atrim=0:1.1,atempo=0.76,afade=t=out:st=1.3:d=0.14,adelay=60:all=1[u];[q]atrim=1.14,asetpts=PTS-STARTPTS,adelay=2490:all=1[v];[u][v]amix=inputs=2:normalize=0:duration=longest[a]','-map','[a]','/tmp/ad/ad-h.wav'],check=True)
def bouclier():
    d=2.2;n=int(d*SR);t=np.arange(n)/SR;a=np.zeros(n)
    for f,g,q in ((98,.5,.7),(196,.7,.9),(293.7,.5,.8),(392,.45,.8),(587.3,.28,.6),(880,.12,.4),(1174,.08,.3)):a+=np.sin(6.283*f*t*(1+.0006*np.sin(6.283*4*t)))*np.exp(-np.maximum(t-.34,0)/q)*np.interp(t,[0,.3,.36],[0,.25,1])*g
    m=int(.4*SR);u=np.arange(m)/SR;add(a,band(m,300,2500)*np.exp(-u/.05),.33,.8);v=int(.36*SR);add(a,band(v,500,4000)*np.linspace(0,1,v)**2,0,.5);return a
w('ad-s',bouclier(),.6)
N={'G':'4-Enferme-derriere-la-herse','S':'5-Bouclier'}
for V in 'GS':
    n,l,v0=json.load(open(f'/tmp/ad/film1600-{V}.json'));l=[('ad-h' if x[0]=='ar-d' else x[0],x[1]) for x in l if x[0]!='vent'];l+=[('ar-v',next(x[1] for x in l if x[0]=='ad-h')+7000)] if V=='S' else [];d=n/30;inp=['-framerate','30','-i',f'/tmp/ad/film1600-{V}/%04d.jpg','-stream_loop','-1','-i',S+'amb.mp3'];f=[f'[1:a]atrim=0:{d},volume=0.35[m0]'];k=['[m0]']
    for i,(s,t) in enumerate(l):
        p=f'/tmp/ad/{s}.wav';inp+=['-i',p if os.path.exists(p) else S+s+'.mp3'];f.append(f'[{i+2}:a]volume={.7 if s=="lose" else 1},adelay={max(0,int(t-v0))}:all=1[s{i}]');k.append(f'[s{i}]')
    f.append(''.join(k)+f'amix=inputs={len(k)}:normalize=0:duration=longest,atrim=0:{d},alimiter=limit=0.95,afade=t=out:st={d-.5}:d=0.5,aformat=sample_rates=44100:channel_layouts=stereo[a]')
    subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-t',str(d),f'/home/claude/w/out/Defaite-{N[V]}.mp4'],check=True)
