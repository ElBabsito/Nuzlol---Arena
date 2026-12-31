# foule en délire (31/12), à la place du choeur : ar-sort (victoire) et ar-roi (1ère place). python3 foule.py DOSSIER_SOURCES SORTIE
# sources (OpenGameArt) : Gregor Quendel « Free Crowd Cheering Sounds » (CC BY 4.0, zip décompressé) et crowd_shouting_0.ogg (CC0) ; vent et feu du jeu, chaînes de synthèse
import numpy as np,subprocess,os,sys,glob
from scipy.signal import butter,sosfilt,fftconvolve,stft,istft
from scipy.ndimage import median_filter
I,O=sys.argv[1:3];D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');sr=44100
def dec(f,c=1):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac',str(c),'-ar','44100','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,c).copy()
load=lambda f:(lambda x:x/np.abs(x).max())(dec(D+f+'.mp3')[:,0])
F=lambda x,k,f:sosfilt(butter(2,f,k,fs=sr,output='sos'),x,axis=0)
bp=lambda x,a,b:F(x,'band',[a,b]);lp=lambda x,a:F(x,'low',a);hp=lambda x,a:F(x,'high',a)
def sans_sifflets(x):# rabote les traits fins (sifflets de stade) entre 1,9 et 5 kHz
    o=[]
    for c in(0,1):
        f,t,S=stft(x[:,c],sr,nperseg=2048);A=np.abs(S);M=median_filter(A,(41,1));g=np.minimum(1,1.7*M/(A+1e-9));z=(f>1900)&(f<5000);S[z]*=g[z];o.append(istft(S,sr,nperseg=2048)[1][:len(x)])
    return np.stack(o,1)
_S={}
def src(k):
    if k not in _S:
        x=dec(I+'/crowd_shouting_0.ogg' if k==0 else glob.glob(f'{I}/**/* - {k:02} - *.mp3',recursive=True)[0],2);_S[k]=sans_sifflets(x)/np.abs(x).max()
    return _S[k]
vent,feu=load('vent'),load('feu');ARR,CR1=3.35,4.35
def fait(nom,L,roi):
    rng=np.random.default_rng(5);N=int(L*sr);t=np.arange(N)/sr;o=np.zeros((N,2));c=np.zeros((N,2));r=np.zeros((N,2))
    def add(b,at,x,g=1,pan=0):k=int(at*sr);x=x[:max(0,N-k)];b[k:k+len(x),0]+=x*g*(1-max(0,pan));b[k:k+len(x),1]+=x*g*(1+min(0,pan))
    # gradins : passage k du fichier, l'instant s de la source tombe sur at ; v = vitesse (< 1 : voix plus graves, foule plus grande)
    def foule(b,k,s,at,v,g,env,flip=0):
        x=src(k);q=(t-at)*v+s;p=np.arange(len(x))/sr;y=np.stack([np.interp(q,p,x[:,j^flip],0,0) for j in(0,1)],1);b+=y*g*np.interp(t,*zip(*env))[:,None]
    def cran(at,g):
        n=int(.2*sr);u=np.arange(n)/sr;f=rng.uniform(170,240);x=bp(rng.normal(size=n),700,2400)*np.exp(-u*70)*.8
        for z,a,d in((1,.5,24),(2.76,.3,32),(4.1,.12,46)):x+=a*np.sin(6.283*f*z*u+rng.uniform(0,6))*np.exp(-u*d)
        add(o,at,x,g,rng.uniform(-.35,.35))
    # la scène d'avant, inchangée : herse, souffle de la carte, braseros
    n=int(1.45*sr);u=np.linspace(0,1,n);add(o,.14,bp(rng.normal(size=n),50,170)*np.sin(np.pi*u)**.5,.9)
    for i in range(10):cran(.2+i*.133,.12+.008*i)
    cran(1.55,.26)
    n=int(2.5*sr);u=np.linspace(0,1,n);e=u**2.2*np.exp(-np.maximum(0,u-.72)*9)
    for w,pn in((0,-.4),(1,.4)):x=np.resize(vent[w*30000:],n);add(o,1.15,(bp(x,160,600)*(1-u)+bp(x,300,1500)*u)*e,.8,pn)
    def souffle(at,d,g):
        n=int(d*sr);u=np.arange(n)/sr;e=np.minimum(1,u/.28)**1.6*np.exp(-np.maximum(0,u-.3)*2.6)
        for w,pn in((0,-.7),(1,.7)):add(o,at+.05*w,bp(np.resize(feu[w*40000:],n),160,2600)*e*1.3+bp(rng.normal(size=n),70,420)*e*.5,g,pn)
    souffle(2.1,2,.5);roi and souffle(CR1-.12,2.4,.6)
    # 1) la rumeur, étouffée tant que la herse est basse
    R=[(0,0),(.25,1),(L,1)]
    foule(r,10,17,0,.9,1,R);foule(r,10,22,0,.72,.9,R,1);foule(r,0,3,0,.82,.16,R);foule(r,0,14,0,.66,.16,R,1)
    a,b,d=lp(r,380),lp(r,1100),r;w=np.clip((t-.2)/1.35,0,1)[:,None]
    r=(a*np.clip(1-2*w,0,1)*1.5+b*(1-np.abs(2*w-1))*1.15+d*np.clip(2*w-1,0,1))*np.interp(t,[0,1.2,ARR,ARR+1,L],[.55,.6,.9,.5,.4])[:,None]
    # 2) la clameur monte pendant le vol, puis explose à l'arrivée
    M=[(0,0),(1.2,0),(2.2,.12),(3.0,.4),(ARR,.75),(ARR+.4,.6),(L,.3)]
    foule(c,3,6.2,ARR,.94,.8,M);foule(c,1,4.6,ARR,.8,.8,M,1)
    if not roi:E=[(0,0),(ARR-.16,0),(ARR+.1,1),(ARR+1.1,.95),(L-2.6,.6),(L,.32)];k=1
    else:E=[(0,0),(ARR-.16,0),(ARR+.1,1),(L,1)];k=.85
    foule(c,2,4.95,ARR+.03,1,.95*k,E);foule(c,9,14.0,ARR+.05,.93,.8*k,E,1);foule(c,2,5.3,ARR+.09,.8,.85*k,E,1);foule(c,3,6.8,ARR,.68,.9*k,E)
    if roi:# 3) sans pause (souffle retenu refusé) : la clameur continue et enfle pendant que la couronne descend, sommet quand elle se pose, tenu une demi-seconde, puis la foule retombe (délire prolongé refusé)
        G=[(0,0),(ARR+.1,0),(ARR+.5,.22),(CR1-.15,.62),(CR1+.15,1),(L,1)]
        for f,s,dt,v,g,q in((1,5.7,.0,1,1.05,0),(3,6.6,.03,1.05,.9,1),(2,5.0,.06,.88,1.05,0),(4,5.9,.1,.76,1.05,1),(11,68.4,.05,.95,1,0),(11,141.2,.12,.84,1,1),(3,7.2,.0,.6,1.15,0)):foule(c,f,s,CR1+dt,v,g,G,q)
        foule(c,0,8,CR1,1.04,.2,G,1);foule(c,0,19,CR1,.8,.24,G)
        h=np.interp(t,[0,CR1+.5,CR1+.9,CR1+1.4,CR1+2.1,CR1+3,L],[1,1,.6,.33,.15,.05,0])[:,None];c*=h;r*=h
    # écho de l'arène de pierre : premiers retours des gradins puis longue queue
    n=int(2.4*sr);ir=np.exp(-np.arange(n)/sr*2.6)[:,None]*rng.normal(size=(n,2))*.5
    for ms,g in((43,26),(71,20),(118,15),(173,10)):
        for j in(0,1):ir[int((ms+j*9)*sr/1000),j]+=g
    ir/=np.sqrt((ir**2).sum(0));sal=lambda b,k,h:b+k*np.stack([bp(fftconvolve(b[:,j],ir[:,j])[:N],130,h) for j in(0,1)],1)
    o=sal(o,.28,2200);o*=.26/np.abs(o).max()
    m=c+1.0*r;m=m+.55*lp(m,420);m=sal(hp(m,75),.4,3200);q=int(.4*sr);env=np.sqrt(np.convolve((m**2).mean(1),np.ones(q)/q,'same'));m*=(.225 if roi else .19)/env.max()
    x=(o*1.05+m)*np.clip((L-t)/2.2,0,1)[:,None]**1.3;x=np.where(np.abs(x)<.55,x,np.sign(x)*(.55+.4*np.tanh((np.abs(x)-.55)/.4)))
    os.makedirs(O,exist_ok=True);subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','160k',f'{O}/{nom}.mp3'],input=x.astype(np.float32).tobytes(),check=True)
    print(nom,'pic %.2f'%np.abs(x).max(),[round(20*np.log10(np.sqrt((x[int(a*sr/4):int((a+1)*sr/4)]**2).mean())+1e-6)) for a in range(int(L*4))])
fait('ar-sort',7.6,0);fait('ar-roi',8.2,1)
