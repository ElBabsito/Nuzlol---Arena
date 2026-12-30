# sortie de l'arène (30/12) : ar-sort (victoire) et ar-roi (1re place), 3 pistes : A cors, B tambours, C choeur. Sans pas ni enclume (refusés).
# python3 son.py DOSSIER_INSTRUMENTS SORTIE [A|B|C] ; instruments = FluidR3_GM (github gleitz/midi-js-soundfonts, NOM-mp3.js), vent et feu du jeu, chaînes de synthèse
import numpy as np,subprocess,os,sys,re,base64
from scipy.signal import butter,sosfilt,fftconvolve
I,O=sys.argv[1:3];D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');sr=44100
def dec(b):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','-','-ac','1','-ar','44100','-f','f32le','-'],input=b,capture_output=True).stdout,np.float32).copy()
load=lambda f:(lambda x:x/np.abs(x).max())(dec(open(D+f+'.mp3','rb').read()))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x);lp=lambda x,a:sosfilt(butter(2,a,'low',fs=sr,output='sos'),x)
_J,_N={},{}
def note(i,n):
    if (i,n) not in _N:
        if i not in _J:_J[i]=open(f'{I}/{i}.js').read()
        x=dec(base64.b64decode(re.search(r'"%s": "data:audio/mp3;base64,([^"]+)"'%n,_J[i])[1]));k=int(np.argmax(np.abs(x)>.02*np.abs(x).max()));x=x[k:];_N[i,n]=x/np.sqrt((x[:sr]**2).mean())*.1
    return _N[i,n]
vent,feu=load('vent'),load('feu');ARR,CR1=3.35,4.35
def fait(piste,nom,L,roi):
    rng=np.random.default_rng(5);N=int(L*sr);o=np.zeros((N,2));m=np.zeros((N,2));t=np.arange(N)/sr
    def add(b,at,x,g=1,pan=0):k=int(at*sr);x=x[:max(0,N-k)];b[k:k+len(x),0]+=x*g*(1-max(0,pan));b[k:k+len(x),1]+=x*g*(1+min(0,pan))
    def cran(at,g):
        n=int(.2*sr);u=np.arange(n)/sr;f=rng.uniform(170,240);x=bp(rng.normal(size=n),700,2400)*np.exp(-u*70)*.8
        for r,a,d in((1,.5,24),(2.76,.3,32),(4.1,.12,46)):x+=a*np.sin(6.283*f*r*u+rng.uniform(0,6))*np.exp(-u*d)
        add(o,at,x,g,rng.uniform(-.35,.35))
    # scène : herse, souffle de la carte qui passe, braseros
    n=int(1.45*sr);u=np.linspace(0,1,n);add(o,.14,bp(rng.normal(size=n),50,170)*np.sin(np.pi*u)**.5,.9)
    for i in range(10):cran(.2+i*.133,.12+.008*i)
    cran(1.55,.26)
    n=int(2.5*sr);u=np.linspace(0,1,n);e=u**2.2*np.exp(-np.maximum(0,u-.72)*9)
    for c,pn in((0,-.4),(1,.4)):x=np.resize(vent[c*30000:],n);add(o,1.15,(bp(x,160,600)*(1-u)+bp(x,300,1500)*u)*e,.8,pn)
    def souffle(at,d,g):
        n=int(d*sr);u=np.arange(n)/sr;e=np.minimum(1,u/.28)**1.6*np.exp(-np.maximum(0,u-.3)*2.6)
        for c,pn in((0,-.7),(1,.7)):add(o,at+.05*c,bp(np.resize(feu[c*40000:],n),160,2600)*e*1.3+bp(rng.normal(size=n),70,420)*e*.5,g,pn)
    souffle(2.1,2,.5);roi and souffle(CR1-.12,2.4,.6)
    # musique : (instrument, notes, début, durée, force, montée)
    def joue(i,ns,at,d,g,mo=.03,r=.5):
        for j,q in enumerate(ns.split()):
            for w,pn in((0,-.35),(.011,.35)):# deux joueurs, un peu décalés
                x=note(i,q);n=min(len(x),int((d+r)*sr));u=np.arange(n)/sr;e=np.minimum(1,u/mo)**1.4*np.where(u<d,1,np.exp(-(u-d)*5/r));add(m,at+w+.006*j,x[:n]*e,g/len(ns.split())**.5,pn+(j%3-1)*.2)
    def roule(at,b,g,i='timpani',q='D2'):# roulement qui monte
        x=at
        while x<b-.03:v=((x-at)/(b-at))**1.8;joue(i,q,x,.25,g*(.12+.88*v),.002,.3);x+=.085
    if piste=='A':# deux notes de cor, la quinte ; 1re place : tout le pupitre s'ouvre en majeur
        joue('french_horn','A2 A3',2.55,.62,.8,.05,.25);joue('french_horn','D3 A3 D4',ARR-.1,1.9 if not roi else .95,1.15,.05,1.1 if not roi else .3);joue('trombone','D2 A2',ARR-.1,1.6 if not roi else .9,.6,.08,.9);joue('timpani','D2',ARR-.08,1.2,.8,.002,.8)
        if roi:
            roule(3.55,CR1,.75);joue('french_horn','E3 A3 E4',4.0,.3,.9,.03,.12);joue('french_horn','D3 A3 D4 Gb4 A4',CR1,2.3,1.75,.03,1.2);joue('brass_section','D3 A3 D4',CR1,2.0,.85,.05,1.2);joue('trombone','D2 A2 D3',CR1,2.2,1.1,.04,1.2);joue('timpani','D2',CR1,1.6,1.5,.002,1)
    if piste=='B':# tambours de guerre puis bourdon de cuivres graves
        for a,g in((2.3,.5),(2.62,.6),(2.94,.75),(3.1,.7)):joue('taiko_drum','D2 A2',a,.5,g,.002,.4)
        joue('taiko_drum','A1 D2 D3',ARR-.08,1.4,1.5,.002,1);joue('timpani','D2',ARR-.08,1.4,.9,.002,1);joue('tuba','D2 A2',ARR-.1,1.5 if not roi else .9,.65,.12,1.);joue('trombone','D3 A3',ARR-.1,1.4 if not roi else .8,.5,.12,1.)
        if roi:
            for k in range(8):joue('taiko_drum','D2 A2' if k%2 else 'A1 D2',3.6+k*.094,.3,.4+.11*k,.002,.3)
            joue('taiko_drum','A1 D2 D3',CR1,1.8,2.2,.002,1);joue('timpani','D2 A2',CR1,1.6,1.4,.002,1);joue('trombone','D2 A2 D3 A3',CR1,2.2,1.35,.05,1.2);joue('french_horn','D3 A3 D4 A4',CR1,2.3,1.3,.06,1.2)
            for a,g in((4.95,.7),(5.12,.6),(5.29,1.1)):joue('taiko_drum','A1 D2',a,.7,g,.002,.6)
    if piste=='C':# choeur qui enfle ; 1re place : trois accords qui montent
        joue('string_ensemble_1','D2 A2 D3',2.0,ARR-2.0,.5,1.2,.5);joue('choir_aahs','D3 A3',2.2,ARR-2.25,.6,1.1,.4)
        if not roi:joue('choir_aahs','D3 A3 D4 Gb4',ARR-.08,1.7,1.15,.09,1.3);joue('string_ensemble_1','D2 D3 A3',ARR-.08,1.7,.75,.1,1.3);joue('timpani','D2',ARR-.05,1.2,.55,.002,.9)
        else:
            for a,d,c,s,g in((ARR-.08,.5,'Bb2 F3 Bb3 D4','Bb1 Bb2 F3',.9),(3.83,.5,'C3 G3 C4 E4','C2 C3 G3',1.1),(CR1,2.4,'D3 A3 D4 Gb4 A4','D2 A2 D3 A3',1.8)):
                joue('choir_aahs',c,a,d,g,.06,.25 if d<1 else 1.3);joue('string_ensemble_1',s,a,d,g*.75,.06,.25 if d<1 else 1.3)
            roule(3.7,CR1,.6);joue('timpani','D2',CR1,1.6,1.3,.002,1);joue('french_horn','D3 A3 D4',CR1,2.2,.8,.08,1.2)
            for k,q in enumerate('D4 Gb4 A4 D5 Gb5 A5 D6'.split()):joue('orchestral_harp',q,CR1-.02+k*.055,1.2,.3,.002,.8)
    n=int(2.6*sr);ir=np.exp(-np.arange(n)/sr*2.4)[:,None]*rng.normal(size=(n,2));ir/=np.sqrt((ir**2).sum(0));sal=lambda b,k,h:b+k*np.stack([bp(fftconvolve(b[:,c],ir[:,c])[:N],130,h) for c in(0,1)],1)
    o=sal(o,.28,2200);m=np.stack([lp(m[:,c],5200) for c in(0,1)],1);m=sal(m,.5,3000)
    o*=.26/np.abs(o).max();m*=(.72 if roi else .56)/np.abs(m).max();x=(o+m)*np.clip((L-t)/1.4,0,1)[:,None];x=np.tanh(x*1.1)/1.1
    os.makedirs(O,exist_ok=True);subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','128k',f'{O}/{nom}.mp3'],input=x.astype(np.float32).tobytes(),check=True)
    print(piste,nom,'pic %.2f'%np.abs(x).max(),[round(20*np.log10(np.sqrt((x[int(a*sr/2):int((a+1)*sr/2)]**2).mean())+1e-6)) for a in range(int(L*2))])
if len(sys.argv)>3:fait(sys.argv[3],'ar-sort',6.6,0);fait(sys.argv[3],'ar-roi',8.6,1)
else:
    B=O
    for p in'ABC':O=f'{B}/{p}';fait(p,'ar-sort',6.6,0);fait(p,'ar-roi',8.6,1)
