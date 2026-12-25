src=open('son.py').read().split('# feu de la forge')[0];exec(src)
import os
def sv(n,x,pk):
    x=np.asarray(x);x=x if x.ndim==2 else np.stack([x,x],1);x=x/abs(x).max()*pk;f=min(len(x),900);x[-f:]*=np.linspace(1,0,f)[:,None]
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ac','2','-ar','44100','-i','-','-c:a','libmp3lame','-b:a','128k',f'/home/claude/nuzlol---arena/snd/{n}.mp3'],input=x.astype('f4').tobytes())
def mix(L,*p):
    z=np.zeros(int(L*SR))
    for x,t,v in p:i=int(t*SR);x=x[:len(z)-i];z[i:i+len(x)]+=x*v
    return z
s=souffle(.5,150,1500)
sv('as-arc',mix(.75,(bois(),0,.3),(corde(),.04,.3),(s,0,.12)),.34)
sv('as-chaine',mix(.8,(bois(),0,.16),(chaine(),.01,.32),(s,0,.12)),.32)
sv('as-metal',mix(.7,(metal(.9),0,.34),(bois(),0,.16),(s,0,.12)),.36)
sv('as-bois',mix(.6,(bois(),0,.34),(metal(1.25),0,.1),(s,0,.12)),.34)
sv('as-grave',mix(.9,(metal(.5),0,.34),(bois(),0,.24),(s,0,.12)),.4)
# validation : vol 0,03 ; pose 0,60 ; marteau 0,86 ; impact 1,05 (mêmes temps que l'animation)
out[:]=0;t0=0;put(souffle(.62,250,2600),.03,.16);put(metal(.62),.60,.22);put(souffle(.24,300,3000),.86,.24)
g=ld('forge')[int(.045*SR):][:int(.33*SR)];L=int(1.6*SR);ta=np.arange(L)/SR
put(g*np.minimum(1,(len(g)-np.arange(len(g)))/2500)[:,None],1.05,1.0);put(ring([521,1312,2140,3370,4720],[3.2,4.5,6.5,9,13],1.6)*.2,1.05,1);put(np.sin(2*np.pi*62*ta*(1+.5*np.exp(-ta*30)))*np.exp(-ta*9),1.05,.5);put(bruit(.9,2500,9000,6),1.07,.12)
sv('as-forge',out[:int(2.75*SR)],.85)
