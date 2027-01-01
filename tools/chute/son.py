# la chute (MAQUETTE, sons provisoires de synthèse) : ch-souffle = une carte s'éteint ; ch-corde = la corde grince, 1re rupture à 1,4 s, 2e à 2,02 s, tout part dans le vide. python3 son.py SORTIE
import numpy as np,sys,subprocess
sr=44100;r=np.random.default_rng(5);O=sys.argv[1]
def bp(x,a,b):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(F/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4),len(x))
def mix(L,ev):
    o=np.zeros((int(L*sr),2))
    for at,x,g,p in ev:k=int(at*sr);x=x[:len(o)-k]*g;o[k:k+len(x),0]+=x*(1-max(0,p));o[k:k+len(x),1]+=x*(1+min(0,p))
    return o
def sort(n,o,v):
    o=np.tanh(o/np.abs(o).max()*1.2)*v;subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-b:a','128k',f'{O}/{n}.mp3'],input=o.astype('f4').tobytes(),check=True)
U=lambda d:np.arange(int(d*sr))/sr
def souffle():u=U(1.1);return bp(r.normal(size=len(u)),180,1500)*np.minimum(1,u/.035)*np.exp(-u*5.5)
def grince(d,f0,f1):# corde sous tension : elle accroche et glisse (petits chocs irréguliers), filtrée par les fibres
    x=np.zeros(int(d*sr));t=0
    while t<d:x[min(len(x)-1,int(t*sr))]+=r.uniform(.5,1);t+=1/np.interp(t,[0,d],[f0,f1])*r.uniform(.72,1.3)
    u=U(.05);k=sum(a*np.sin(6.283*f*u)*np.exp(-u*q) for f,a,q in((310,1,90),(640,.8,130),(1180,.5,190),(2100,.22,260)));y=np.convolve(x,k)[:len(x)];v=U(d);return y[:len(v)]*np.sin(np.pi*np.minimum(1,v/d))**.6
def toron():u=U(.09);return bp(r.normal(size=len(u)),900,6000)*np.exp(-u*75)
def rupture():u=U(.9);return bp(r.normal(size=len(u)),300,7000)*np.exp(-u*38)*1.6+bp(r.normal(size=len(u)),60,420)*np.exp(-u*11)*3+np.sin(6.283*(62*u+4*(1-np.exp(-18*u))))*np.exp(-u*8)*.8
a=souffle();u=U(1.1);sort('ch-souffle',mix(1.15,[(0,a,1,-.1),(.02,np.sin(6.283*70*u)*np.exp(-u*12),.12,0)]),.42)
u=U(3.2);chute=bp(r.normal(size=len(u)),90,900)*np.interp(u,[0,.7,1.3,3.2],[0,.9,1,0])**1.3
sort('ch-corde',mix(5.2,[(0,grince(.5,26,40),.5,.3),(.45,grince(.55,24,52),.7,.35),(.95,grince(.44,34,85),.95,.4)]+[(1.4*k,toron(),g,.4) for k,g in((.18,.5),(.5,.6),(.74,.75),(.9,.85))]+[(1.4,rupture(),1,.35),(2.02,rupture(),.85,-.35),(1.55,chute,.55,0)]),.8)
