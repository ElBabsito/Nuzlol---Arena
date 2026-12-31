# le voyage (31/12) : va = on plonge dans la brume, revient = on recule. Vent du jeu filtré, sans mélodie. python3 son.py
import numpy as np,subprocess,os
from scipy.signal import butter,sosfilt
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd/');sr=44100
v=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',D+'vent.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).copy();v/=np.abs(v).max()
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
def fait(nom,L,pic,g,inv):
    n=int(L*sr);t=np.arange(n)/sr;o=np.zeros((n,2))
    e=np.where(t<pic,(t/pic)**1.8,np.exp(-(t-pic)*3.1))*np.clip((L-t)/.35,0,1);m=np.clip(t/pic,0,1) if not inv else np.clip(1-t/L,0,1)
    for c in(0,1):
        x=np.resize(v[20000+c*37000:],n);r=np.random.default_rng(c).normal(size=n)*.25
        o[:,c]=(bp(x+r,120,480)*1.5*(1-m*.5)+bp(x+r,350,1500)*m**1.5*.9+bp(r,45,130)*1.6)*e
    o*=g/np.abs(o).max();subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','112k',f'{D}{nom}.mp3'],input=o.astype(np.float32).tobytes(),check=True)
fait('va',1.9,.58,.5,0);fait('revient',1.7,.36,.38,1)
# passe = l'or brûlé : le feu du jeu qui court, sans mélodie
f=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',D+'feu.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).copy();f/=np.abs(f).max();n=int(1.7*sr);t=np.arange(n)/sr;o=np.zeros((n,2));e=np.minimum(1,t/.32)**1.5*np.exp(-np.maximum(0,t-.7)*3.4)*np.clip((1.7-t)/.3,0,1)
for c in(0,1):
    r=np.random.default_rng(c).normal(size=n);o[:,c]=(bp(np.resize(f[c*30000:],n),300,5200)*2+bp(r,140,900)*.32+bp(r*(np.repeat(np.random.default_rng(c+5).random(n//60+1)**14,60)[:n]),1200,6500)*1.5)*e
o*=.42/np.abs(o).max();subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','112k',f'{D}passe.mp3'],input=o.astype(np.float32).tobytes(),check=True)
