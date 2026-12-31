# herse et défaite (31/12), même foule que la victoire. python3 son.py DOSSIER_SOURCES SORTIE [NOM...]
#   ar-foule : rumeur en boucle, herse ouverte ; ar-d : la herse tombe derrière le champion (choc 1,15 s) ; ad-herse : défaite (levée 0,15 à 1,5, choc 2,5) ; ad-bouclier : il apparaît (0,35) ; ar-v : la herse se rouvre (0 à 1,2), le champion ressort
# sources OpenGameArt, dossier n/NOM_DE_LA_PAGE : chain-winch-sounds, iron-door, impact, 100-cc0-metal-and-wood-sfx, door-open-door-close-set, metal-interactions, oooooooooooooo (CC0), rockmetal-slide (Hansjörg Malthaner, CC BY) ; foule : voir tools/victoire/foule.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../victoire/foule.py')).read().split('def fait(')[0])
QUI=sys.argv[3:];_B={}
def brut(f):
    if f not in _B:x=dec(glob.glob(glob.escape(f'{I}/n/')+f,recursive=True)[0])[:,0];_B[f]=x/np.abs(x).max()
    return _B[f]
WI=lambda k:f'chain-winch-sounds/x/winch - Marker #{k}.wav';CC='100-cc0-metal-and-wood-sfx/x/'
vit=lambda x,v:np.interp(np.arange(0,len(x)-1,v),np.arange(len(x)),x)
def fondu(x,a=.01,b=.05):u=np.arange(len(x))/sr;return x*np.minimum(1,u/a)*np.clip((len(x)/sr-u)/b,0,1)
class Son:
    def __init__(s,L,g=3):s.L=L;s.N=int(L*sr);s.t=np.arange(s.N)/sr;s.o=np.zeros((s.N,2));s.m=np.zeros((s.N,2));s.r=np.random.default_rng(g)
    def add(s,at,x,g=1,pan=0,b=None):
        b=s.o if b is None else b;k=int(at*sr);x=x[:max(0,s.N-k)];b[k:k+len(x),0]+=x*g*(1-max(0,pan));b[k:k+len(x),1]+=x*g*(1+min(0,pan))
    def foule(s,k,a,at,v,g,env,flip=0,b=None):# comme foule.py
        x=src(k);q=(s.t-at)*v+a;p=np.arange(len(x))/sr;y=np.stack([np.interp(q,p,x[:,j^flip],0,0) for j in(0,1)],1)*g*np.interp(s.t,*zip(*env))[:,None]
        if b is None:s.m+=y
        else:b+=y
    def leve(s,a,b,g=1):# chaînes lourdes qu'on enroule, fer qui racle la pierre, grondement
        d=b-a
        for k,v,h,pn in((9,.62,.5,-.35),(7,.55,.55,.3),(9,.8,.22,.1)):
            x=vit(brut(WI(k)),v);x=np.resize(x[int(.1*sr):int(2.3*sr/v*.95)],int(d*sr));s.add(a,fondu(lp(x,3200),.05,.12),h*g,pn)
        for f,at,pn in((1,0,-.5),(2,d*.45,.5)):x=vit(brut(f'rockmetal-slide/rock_metal_slide_{f}.wav'),.62);s.add(a+at,fondu(lp(x[:int((d-at)*sr)],2600),.08,.15),.5*g,pn)
        x=vit(brut('iron-door/iron_door_0.ogg'),.5);s.add(a,fondu(x[:int(d*sr)],.03,.2),.6*g)
        n=int(d*sr);s.add(a,fondu(bp(s.r.normal(size=n),45,160),.15,.15),.5*g)
        s.add(b-.02,vit(brut(CC+'metal_slam_01.ogg'),.75),.45*g)
    def tombe(s,a,g=1):# la chaîne file, choc sourd du fer sur la pierre, elle finit de vibrer, gravats
        x=vit(brut(WI(9)),1.15)[int(.4*sr):];s.add(a-.24,fondu(lp(x[:int(.25*sr)],4500),.03,.02),.5*g)
        for f,v,h in((CC+'metal_slam_01.ogg',.5,1),('impact/x/qubodupImpact/qubodupImpactStone.flac',.55,1),('impact/x/qubodupImpact/qubodupImpactMetal.flac',.5,.55),('door-open-door-close-set/x/qubodup-DoorSet/flac/qubodup-DoorClose04.flac',.6,.8),(CC+'metal_sheet_03.ogg',.42,.3),(CC+'metal_hit_03.ogg',.4,.35)):
            x=vit(brut(f),v);k=int(np.argmax(np.abs(x)>.3));s.add(a-min(k/sr,.03),x[max(0,k-int(.03*sr)):],h*g)
        n=int(1.1*sr);u=np.arange(n)/sr;s.add(a,np.sin(6.283*(44*u+5*(1-np.exp(-14*u))))*np.exp(-u*4.5),.9*g)
        x=vit(brut(WI(7)),.7);u=np.arange(len(x))/sr;s.add(a+.12,lp(x,2400)*np.exp(-u*2.2),.3*g,.25)
        for _ in range(26):n=int(.03*sr);s.add(a+.06+.9*s.r.random()**1.6,bp(s.r.normal(size=n),500,2600)*np.exp(-np.arange(n)/280),s.r.uniform(.03,.13)*g,s.r.uniform(-.7,.7))
    def oh(s,at,g,n=34,v0=1,chute=.24,d=1.5):# « oooh » : la même voix de groupe, démultipliée, qui descend (jamais la fin moqueuse de l'original)
        x=brut('oooooooooooooo/oooooooooo.ogg');p=np.arange(len(x))/sr;q=np.zeros((s.N,2))
        for i in range(n):
            v=v0*s.r.choice([.62,.7,.78,.86,.95,1.05,1.2,1.45])*s.r.uniform(.96,1.04);T=d*s.r.uniform(.85,1.2);u=np.arange(int(T*sr))/sr;w=v*(1-chute*np.clip(u/T,0,1)**.8);y=np.interp(.5+np.minimum(np.cumsum(w)/sr,1.02),p,x)
            e=np.minimum(1,u/s.r.uniform(.12,.25))**1.3*np.clip((T-u)/(T*.62),0,1)**1.4;s.add(at+abs(s.r.normal(0,.09)),y*e,s.r.uniform(.5,1),s.r.uniform(-.8,.8),q)
        s.m+=hp(lp(q,2600),150)*g*4.5/n
    def vent(s,a,b,g):
        n=int((b-a)*sr);e=np.sin(np.pi*np.linspace(0,1,n))**.7
        for w,pn in((0,-.4),(1,.4)):s.add(a,bp(np.resize(vent[w*30000:],n),180,1100)*e,g,pn)
    def fin(s,nom,kf,ko,pk,fade=.6,mur=None):
        n=int(2.4*sr);ir=np.exp(-np.arange(n)/sr*2.6)[:,None]*np.random.default_rng(5).normal(size=(n,2))*.5
        for ms,g in((43,26),(71,20),(118,15),(173,10)):
            for j in(0,1):ir[int((ms+j*9)*sr/1000),j]+=g
        ir/=np.sqrt((ir**2).sum(0));sal=lambda b,k,h:b+k*np.stack([bp(fftconvolve(b[:,j],ir[:,j])[:s.N],130,h) for j in(0,1)],1)
        m=s.m+.55*lp(s.m,420)
        if mur is not None:w=np.interp(s.t,*zip(*mur))[:,None];m=m*(1-w)+lp(lp(m,420),700)*1.25*w# w = 1 : la herse est fermée, foule étouffée
        m=sal(hp(m,75),.4,3000)*kf;o=sal(s.o,.3,2400)*ko;x=(o+m)*np.clip((s.L-s.t)/fade,0,1)[:,None]**1.3
        x=np.where(np.abs(x)<pk,x,np.sign(x)*(pk+(.95-pk)*np.tanh((np.abs(x)-pk)/(.95-pk))));ecrit(nom,x)
def ecrit(nom,x):
    os.makedirs(O,exist_ok=True);subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','144k',f'{O}/{nom}.mp3'],input=x.astype(np.float32).tobytes(),check=True)
    print(nom,'pic %.2f'%np.abs(x).max(),[round(20*np.log10(np.sqrt((x[a:a+sr//4]**2).mean())+1e-6)) for a in range(0,len(x)-999,sr//4)])
if not QUI or 'ar-foule' in QUI:# boucle de 14 s, fondu croisé de 2 s
    s=Son(16);P=[(0,1),(16,1)]
    for k,a,v,g,f in((10,15.5,.9,.8,0),(10,17,.72,.8,1),(9,2,.8,.35,0),(0,2,.85,.12,1),(0,9,.68,.14,0)):s.foule(k,a,0,v,g,P,f)
    s.foule(9,20,4,.8,.5,[(0,0),(4,0),(6,1),(9,1),(12,0),(16,0)]);x=lp(hp(s.m,90),1500);k=2*sr;w=np.linspace(0,1,k)[:,None]**.5;y=x[:14*sr].copy();y[:k]=y[:k]*w+x[14*sr:16*sr]*w[::-1];y*=.045/np.sqrt((y**2).mean());ecrit('ar-foule',y)
if not QUI or 'ar-d' in QUI:# il entre : la foule le salue, la herse tombe et la coupe net
    s=Son(5);E=[(0,.35),(.5,.7),(1.1,1),(1.3,.8),(2.2,.45),(5,.2)];s.foule(2,4.3,.5,.95,.8,E);s.foule(3,4.6,.5,.8,.8,E,1);s.foule(1,4.3,.6,.7,.7,E)
    s.leve(.02,.92,.35);s.tombe(1.15);s.fin('ar-d',.42,.36,.6,2.2,[(0,.15),(1.12,.1),(1.2,1),(5,1)])
if not QUI or 'ad-herse' in QUI:# défaite : grondement, choc, « oooh », puis la foule se tait et il reste le vent
    s=Son(8);A=[(0,.1),(1.4,.75),(2.45,1),(2.62,.3),(3.4,.18),(4.6,.07),(6,0),(8,0)]
    s.foule(10,17,0,.85,1.1,A);s.foule(10,22,0,.68,1.1,A,1);s.foule(0,3,0,.75,.32,A);s.foule(0,12,0,.6,.32,A,1);s.foule(9,8,1,.66,.7,A)
    s.oh(2.7,2.5);D=[(0,0),(2.62,0),(2.85,1),(3.3,.55),(4.2,0),(8,0)];s.foule(5,16.5,2.7,.8,.8,D);s.foule(1,20.5,2.7,.66,.8,D,1)
    s.leve(.15,1.5,.75);s.tombe(2.5);s.vent(3.2,7.9,.5);s.fin('ad-herse',.5,.36,.6,1.2,[(0,.85),(1.4,.15),(2.48,.1),(2.56,.3),(3.4,.55),(5,1),(8,1)])
if not QUI or 'ad-bouclier' in QUI:# le bouclier : souffle, fer frappé, la foule retient un cri de surprise
    s=Son(3);n=int(.4*sr);s.add(0,bp(np.resize(vent,n),300,2400)*np.linspace(0,1,n)**2.2,.8)
    for f,v,h in((CC+'metal_slam_01.ogg',.62,.9),('impact/x/qubodupImpact/qubodupImpactMetal.flac',.6,.6),(CC+'metal_sheet_01.ogg',.45,.3),(CC+'metal_hit_03.ogg',.5,.3)):s.add(.35,vit(brut(f),v),h)
    n=int(sr);u=np.arange(n)/sr;s.add(.35,np.sin(6.283*58*u)*np.exp(-u*5),.6);s.oh(.55,.9,30,1.22,-.1,1.1);D=[(0,0),(.5,0),(.8,1),(1.5,.5),(2.6,.1),(3,0)];s.foule(9,13.5,.6,.95,.6,D);s.fin('ad-bouclier',.95,.7,.6,.8,[(0,.5),(3,.6)])
if not QUI or 'ar-v' in QUI:# la herse se rouvre, il ressort : acclamation brève, plus petite qu'une victoire
    s=Son(4.6);E=[(0,0),(.4,.12),(1.2,.6),(1.6,1),(2.2,.85),(3,.35),(4,.08),(4.6,0)];s.foule(2,4.9,1.3,1,.8,E);s.foule(9,14,1.35,.9,.7,E,1);s.foule(3,6.5,1.3,.76,.8,E)
    s.leve(0,1.2,.75);s.fin('ar-v',.3,.36,.6,1.6,[(0,.9),(1.1,.1),(4.6,0)])
