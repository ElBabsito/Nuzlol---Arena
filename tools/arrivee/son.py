# sons des trois arrivées (maquette) : arr-A grondement puis silence, arr-B battements, arr-C vent puis cor lointain. Sans mélodie. python3 son.py DOSSIER_INSTRUMENTS SORTIE ; instruments FluidR3_GM (voir tools/victoire/son.py), vent et feu du jeu
import numpy as np,subprocess,os,sys,re,base64
from scipy.signal import butter,sosfilt,fftconvolve
I,O=sys.argv[1:3];D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');sr=44100
dec=lambda b:np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','-','-ac','1','-ar','44100','-f','f32le','-'],input=b,capture_output=True).stdout,np.float32).copy()
load=lambda f:(lambda x:x/np.abs(x).max())(dec(open(D+f+'.mp3','rb').read()))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x);lp=lambda x,a:sosfilt(butter(2,a,'low',fs=sr,output='sos'),x);_J={}
def note(i,n):
    if i not in _J:_J[i]=open(f'{I}/{i}.js').read()
    x=dec(base64.b64decode(re.search(r'"%s": "data:audio/mp3;base64,([^"]+)"'%n,_J[i])[1]));x=x[int(np.argmax(np.abs(x)>.02*np.abs(x).max())):];return x/np.sqrt((x[:sr]**2).mean())*.1
vent,feu=load('vent'),load('feu');sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
def fait(nom,L,comp,rev,crete):
    rng=np.random.default_rng(3);N=int(L*sr);t=np.arange(N)/sr;sec=np.zeros((N,2));mou=np.zeros((N,2))
    def add(b,at,x,g=1,pan=0):k=int(at*sr);x=x[:max(0,N-k)];b[k:k+len(x),0]+=x*g*(1-max(0,pan));b[k:k+len(x),1]+=x*g*(1+min(0,pan))
    def boum(b,at,g,f=58,d=.9):u=np.arange(int(d*sr))/sr;ph=np.cumsum(f*(.55+.45*np.exp(-u*9)))/sr;add(b,at,np.sin(6.283*ph)*np.exp(-u*5.5/d)*np.minimum(1,u/.006),g)
    def embrase(at,g):# la lumière revient : souffle de feu large, sans choc
        for c,pn in((0,-.7),(1,.7)):
            n=int(1.9*sr);u=np.arange(n)/sr;e=np.minimum(1,u/.1)**1.5*np.exp(-np.maximum(0,u-.12)*2.7);add(sec,at,(bp(np.resize(feu[c*40000:],n),120,2200)*1.1+bp(rng.normal(size=n),70,500)*.55+bp(rng.normal(size=n),600,2600)*.12*np.exp(-u*4))*e,g,pn)
        boum(sec,at+.03,.42*g,52,1.1)
    comp(locals())
    n=int(3*sr);ir=np.exp(-np.arange(n)/sr*2)[:,None]*rng.normal(size=(n,2));ir/=np.sqrt((ir**2).sum(0));w=np.stack([bp(fftconvolve(mou[:,c],ir[:,c])[:N],60,2600) for c in(0,1)],1);o=sec+mou+rev*w
    o*=np.clip((L-t)/.4,0,1)[:,None];o=np.tanh(o/np.abs(o).max()*1.5);o*=crete/np.abs(o).max();subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','160k',f'{O}/{nom}.mp3'],input=o.astype(np.float32).tobytes(),check=True);r=lambda a,b:round(float(20*np.log10(np.sqrt((o[int(a*sr):int(b*sr)]**2).mean())+1e-6)),1);print(nom,[r(a/2,a/2+.5) for a in range(int(L*2))])
def A(z):
    t,N,rng,sec,mou,add=[z[k] for k in('t','N','rng','sec','mou','add')];e=(.08+.92*np.clip(t/2.44,0,1)**2)*np.clip(t/.25,0,1)*np.where(t<2.45,1,np.exp(-(t-2.45)*45))# coupé net : le silence
    for c,pn in((0,-.5),(1,.5)):
        x=rng.normal(size=N);add(sec,0,(bp(x,28,75)*2.3+bp(x,75,190)*.8*np.clip(t/2.4,0,1)+bp(np.resize(vent[c*50000:],N),150,700)*.9*np.clip(t/2.4,0,1)**2)*e*(1+.18*np.sin(6.283*(5+2.5*t)*t)),.9,pn)
        y=np.resize(feu[c*60000:],N);add(sec,0,bp(y,200,1800)*e*sm(.7,1.6,t),.55,pn)
    for n,g,f in(('A0',.9,1),('E1',.5,1.003)):x=np.resize(note('contrabass',n)[:int(2.2*sr)],N);add(sec,0,lp(x,420)*e*(.75+.25*np.sin(6.283*9*t)),g*2.4)
    x=note('tuba','A1')[:int(1.5*sr)];u=np.arange(len(x))/sr;add(sec,.95,lp(x,500)*np.clip(u/1.4,0,1)**2,1.5)
    z['boum'](mou,.02,.5,50,1.1);z['embrase'](2.97,1.0)
def B(z):
    BT=[.15,.98,1.6,2.05,2.36,2.58];t,N,rng,sec,mou,add=[z[k] for k in('t','N','rng','sec','mou','add')];tk,tm=note('taiko_drum','A1'),note('taiko_drum','D2')
    def bat(at,g,f):
        z['boum'](mou,at,1.15*g,f,.55)
        for x,k,c in((tk,1.7,210),(tm,1.1,330)):x=lp(x[:int(.7*sr)],c);add(mou,at,x*np.exp(-np.arange(len(x))/sr*5),k*g)
    for i,b in enumerate(BT):
        g=.62+.1*i;bat(b,g,60+i*1.5)
        if i<4:bat(b+.19-.02*i,g*.52,50)
    e=np.clip(t/2.7,0,1)**2.2*np.where(t<2.74,1,np.exp(-(t-2.74)*30))
    for c,pn in((0,-.5),(1,.5)):add(sec,0,(bp(rng.normal(size=N),35,110)*.8+bp(np.resize(vent[c*50000:],N),180,900)*.5)*e,.55,pn)
    z['embrase'](3.12,.85)
def C(z):
    t,N,rng,sec,mou,add=[z[k] for k in('t','N','rng','sec','mou','add')];P=1.62;u=np.clip(t/P,0,1)
    e=(.1+.9*u**1.5)*np.clip(t/.15,0,1)*np.where(t<P,1,np.exp(-(t-P)*2.6)*.75+.05)*np.clip((4.2-t)/.8,0,1)
    for c,pn in((0,-.8),(1,.8)):
        x=np.resize(vent[c*50000:],N)+rng.normal(size=N)*.12;add(sec,0,(bp(x,120,420)*1.5*(1-.5*u)+bp(x,380,1300)*1.1*u+bp(x,1200,3200)*.55*u**3)*e*(1+.16*np.sin(6.283*(1.7+c*.4)*t+c)),1.25,pn)
        add(sec,0,bp(rng.normal(size=N),35,95)*e,.9,pn)
    z['boum'](mou,P,.36,48,1.3)
    def cor(i,n,at,d,g,mo,pan,c):
        x=note(i,n);x=np.concatenate([x[:int(2.0*sr)],np.zeros(sr)]);v=np.arange(len(x))/sr;add(mou,at,lp(x,c)*np.clip(v/mo,0,1)**1.5*np.where(v<d,1,np.exp(-(v-d)*3.2)),g,pan)
    for n,g,pn in(('D2',1.0,-.25),('A2',.75,.25),('D3',.55,0)):cor('french_horn',n,P+.04,1.35,g,.22,pn,1100)
    cor('trombone','D2',P+.06,1.3,.55,.3,0,700);cor('contrabass','D1',P,1.5,.8,.2,0,500)
fait('arr-A',5,A,.35,.66);fait('arr-B',4.9,B,.45,.72);fait('arr-C',5.2,C,.9,.66)
