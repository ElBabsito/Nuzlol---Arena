# sortie de l'arène (30/12) : ar-sort (2e et 3e place) et ar-roi (1re place). Que des bruits de la scène, aucune mélodie. Instants = ARS dans index.html
# chaînes et fer = synthèse (comme tools/arene/son.py) ; feu, vent, forge = sons du jeu
import numpy as np,subprocess,os,sys
from scipy.signal import butter,sosfilt,fftconvolve
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');O=sys.argv[1] if len(sys.argv)>1 else D;sr=44100
load=lambda f:(lambda x:x/np.abs(x).max())(np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',D+f+'.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).copy())
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x);lp=lambda x,a:sosfilt(butter(2,a,'low',fs=sr,output='sos'),x)
PAS=[1.5,2.08,2.66,3.24,3.82];ARR=4.35;CR1=5.75;vent,feu,forge=load('vent'),load('feu'),load('forge')
def fait(nom,L,roi):
    rng=np.random.default_rng(5);N=int(L*sr);o=np.zeros((N,2))
    def add(at,x,g=1,pan=0):
        k=int(at*sr);x=x[:max(0,N-k)];o[k:k+len(x),0]+=x*g*(1-max(0,pan));o[k:k+len(x),1]+=x*g*(1+min(0,pan))
    def cran(at,g):# maillon de chaîne qui passe
        n=int(.2*sr);u=np.arange(n)/sr;f=rng.uniform(170,240);x=bp(rng.normal(size=n),700,2600)*np.exp(-u*70)*.8
        for r,a,d in((1,.5,24),(2.76,.3,32),(4.1,.12,46)):x+=a*np.sin(6.283*f*r*u+rng.uniform(0,6))*np.exp(-u*d)
        add(at,x,g,rng.uniform(-.35,.35))
    def boum(at,f,g,d):n=int(1.4*sr);u=np.arange(n)/sr;add(at,np.sin(6.283*(f*u+f*.7/22*(1-np.exp(-22*u))))*np.exp(-u*d)*np.minimum(1,u*400),g)
    def pas(at,g):# pas lourd dans le sable : poids, puis grain qui crisse
        boum(at,52,.85*g,15);n=int(.42*sr);u=np.arange(n)/sr
        add(at,bp(rng.normal(size=n),180,900)*np.exp(-u*26)*np.minimum(1,u*120),.75*g);gr=np.repeat(rng.random(n//90+1)**3,90)[:n]
        add(at+.03,bp(rng.normal(size=n)*gr,900,3800)*np.sin(np.pi*np.minimum(1,u/.34))**1.5,.95*g,rng.uniform(-.2,.2))
        for z in(.02,.09):n2=int(.12*sr);v=np.arange(n2)/sr;add(at+z,sum(np.sin(6.283*q*v+rng.uniform(0,6)) for q in(640,1010,1530))*np.exp(-v*60),.035*g,rng.uniform(-.4,.4))
    # herse : la chaîne se tend, le fer frotte la pierre, elle se cale en haut
    n=int(1.75*sr);u=np.linspace(0,1,n);add(.18,bp(rng.normal(size=n),50,170)*np.sin(np.pi*u)**.5,1.5);add(.2,bp(rng.normal(size=n),300,900)*np.sin(np.pi*u)*(.6+.4*np.sin(6.283*9*u*1.75)),.22)
    for i in range(12):cran(.24+i*.133,.20+.012*i)
    cran(1.86,.5);boum(1.86,62,.6,8)
    # l'air de l'arène sort par la porte et reste derrière lui
    for c in(0,1):
        t=np.arange(N)/sr;e=np.clip((t-.5)/1.4,0,1)**1.5*np.clip((L-t)/2.2,0,1);o[:,c]+=bp(np.resize(vent[c*30000:],N),140,750)*e*.55
    for i,p in enumerate(PAS):pas(p,.42+.16*i)
    # les braseros s'emballent
    def souffle(at,d,g):
        n=int(d*sr);u=np.arange(n)/sr;e=np.minimum(1,u/.28)**1.6*np.exp(-np.maximum(0,u-.3)*2.6)
        for c,pn in((0,-.7),(1,.7)):add(at+.07*c,bp(np.resize(feu[c*40000:],n),160,2600)*e*1.5+bp(rng.normal(size=n),70,420)*e*.8,g,pn)
    souffle(2.75,2.2,.8);boum(ARR-.02,46,.9,6);n=int(.5*sr);v=np.arange(n)/sr;add(ARR-.1,bp(rng.normal(size=n),250,1600)*np.sin(np.pi*np.minimum(1,v/.4))**2,.35)
    if roi:# la couronne : un souffle qui descend, puis de l'or massif qui se pose ; étincelles
        n=int(1.25*sr);u=np.linspace(0,1,n);x=np.resize(vent[50000:],n);add(4.55,(bp(x,500,1700)*(1-u)+bp(x,160,600)*u)*np.sin(np.pi*u**1.4)**1.2,.75)
        ix=np.arange(0,len(forge)-1,.5);f=np.interp(ix,np.arange(len(forge)),forge);k=int(np.argmax(np.abs(f)>.35));f=lp(f[max(0,k-150):],1500);add(CR1,f/np.abs(f).max(),.62)
        for h,g,d in((58,1.0,3.),(87,.45,2.4),(116,.3,2.2)):boum(CR1,h,g,d)
        souffle(CR1-.12,2.6,1.0)
        for _ in range(60):
            m=int(rng.uniform(300,1100));add(CR1+.05+rng.random()**1.5*2.4,bp(rng.normal(size=2400),1400,5200)*np.exp(-np.arange(2400)/m),rng.uniform(.02,.09),rng.uniform(-.9,.9))
    m=int(1.7*sr);ir=np.exp(-np.arange(m)/sr*3.2)[:,None]*rng.normal(size=(m,2));ir/=np.sqrt((ir**2).sum(0));o+=.3*np.stack([bp(fftconvolve(o[:,c],ir[:,c])[:N],110,2200) for c in(0,1)],1)
    t=np.arange(N)/sr;o*=np.clip((L-t)/1.,0,1)[:,None];o=np.tanh(o*1.05);o*=(.74 if roi else .66)/np.abs(o).max()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','128k',f'{O}/{nom}.mp3'],input=o.astype(np.float32).tobytes(),check=True)
    r=[20*np.log10(np.sqrt((o[int(a*sr/2):int((a+1)*sr/2)]**2).mean())+1e-6) for a in range(int(L*2))];print(nom,[round(x) for x in r])
fait('ar-sort',6.2,0);fait('ar-roi',9.2,1)
