# Vidéos d'invocation 16:9 PC : base commune (montagne, archer, botte, réunion à vitesse normale) + variantes ; vent continu
import cv2, numpy as np, subprocess, sys, os
os.chdir('/home/claude/w')
W,H,SR=1920,1080,48000
def vread(p,a=0,b=None):
    c=cv2.VideoCapture(p);out=[];i=0
    while True:
        ok,f=c.read()
        if not ok or (b is not None and i>b): break
        if i>=a: out.append(f)
        i+=1
    return out
def aread(p):
    d=subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(d,np.float32).reshape(-1,2).copy()
def seg(a,t0,t1=None): return a[int(t0*SR):(None if t1 is None else int(t1*SR))].copy()
def fades(x,d=0.01):
    n=min(int(d*SR),len(x)//2);r=np.linspace(0,1,n)[:,None];x[:n]*=r;x[-n:]*=r[::-1];return x
def place(buf,x,t):
    i=int(round(t*SR));e=i+len(x)
    if e>len(buf): buf.resize((e,2),refcheck=False)
    buf[i:e]+=x
MON=vread('normale_nettoyee.mp4'); M=aread('normale_nettoyee.mp4')
REU=vread('reunion_kling.mp4'); RA=aread('reunion_kling.mp4')*2.6
BASE=MON[:114]+REU            # 187 images, réunion finie à 7,7917 s
TB=len(BASE)/24
def base_audio():
    b=np.zeros((int(TB*SR)+SR,2),np.float32)
    place(b,fades(seg(M,0,4.75)),0)
    place(b,fades(RA[:int(73/24*SR)]),4.75)
    return b
# lit de vent : segment du plan 1, endroit/envers en fondus enchaînés
S=seg(M,0.45,1.85);xf=int(0.25*SR)
bed=S.copy();k=0
while len(bed)<16*SR:
    nx=(S[::-1] if k%2==0 else S).copy();k+=1
    t=np.linspace(0,np.pi/2,xf)[:,None]
    bed=np.concatenate([bed[:-xf],bed[-xf:]*np.cos(t)+nx[:xf]*np.sin(t),nx[xf:]])
def env(T,pts):
    tt=np.arange(len(T))/SR;xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    return np.interp(tt,xs,ys)[:,None]
def zoom(img,C,T,S,n=11):
    out=[]
    for k in range(1,n+1):
        acc=np.zeros((H,W,3),np.float32)
        for j in range(5):
            p=((k-1+j/4)/n)**2.2;s=1+(S-1)*p;off=np.array(C)+(np.array(T)-np.array(C))*p
            M2=np.array([[s,0,off[0]-s*C[0]],[0,s,off[1]-s*C[1]]])
            acc+=cv2.warpAffine(img,M2,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        out.append((acc/5).astype(np.uint8))
    return out
def flash(last,cards,col,white,hold=48):
    out=[];cd=cv2.resize(cv2.imread(cards),(W,H))
    fl=cv2.addWeighted(np.full((H,W,3),col,np.uint8),.55,np.full((H,W,3),white,np.uint8),.45,0)
    for k in range(4): t=(k+1)/4;out.append(cv2.addWeighted(last,1-t,fl,t,0))
    for k in range(12): e=1-(1-(k+1)/12)**2;out.append(cv2.addWeighted(fl,1-e,cd,e,0))
    return out+[cd]*hold
def write(name,frames,audio,ecl):
    tv=f'/tmp/{name}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',tv],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
    n=int(len(frames)/24*SR);a=np.zeros((n,2),np.float32);m=min(n,len(audio));a[:m]=audio[:m]
    a=np.clip(a,-1,1);open('/tmp/a.f32','wb').write(a.astype(np.float32).tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i',tv,'-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/a.f32','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k',name],check=True)
    print(name,'durée',len(frames)/24,'éclair',ecl)
def addwind(a,pts):
    n=max(len(a),1);w=bed[:len(a)]*env(a[:len(bed)],pts)[:len(bed)];a[:len(w)]+=w;return a
GOLD=(60,190,255);WHITE=(225,245,255);ORANGE=(40,150,255)
var=sys.argv[1:]
common=[(0,0),(1.70,0),(1.875,1),(3.375,1),(3.55,.4)]
if 'nor' in var:
    last=REU[-1];fr=BASE+[last]*6+zoom(last,(900,600),(960,560),1.6);E=len(fr)/24
    fr+=flash(fr[-1],'cards_nor.png',GOLD,WHITE)
    a=base_audio();place(a,fades(seg(M,10.2083)),TB)
    a=addwind(a,common+[(TB-.2,.4),(TB,1),(E-.2,1),(E+.3,0)])
    write('Variante 1 normale 16-9 montage v3.mp4',fr,a,E)
if 'epi' in var:
    fr=BASE+MON[172:];E=(len(BASE)+90)/24
    a=base_audio();place(a,fades(seg(M,7.1667)),TB)
    a=addwind(a,common+[(TB+3.0,.4),(TB+3.05,1),(E-.2,1),(E+.3,0)])
    write('Variante 3 epique 16-9 montage v3.mp4',fr,a,E)
if 'leg' in var:
    AU=vread('aura_kling.mp4');AA=aread('Aura B sans scintillement.mp4');LV=aread('legendaire_vertical.mp4')
    fr=BASE+AU[1:];last=fr[-1];FS=len(fr)/24
    fr+=[last]*6+zoom(last,(830,640),(960,560),1.6);E=len(fr)/24
    fr+=flash(fr[-1],'cards_leg.png',ORANGE,WHITE)
    a=base_audio();x=seg(AA,1/24);x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];place(a,x,TB)
    y=fades(seg(LV,10.75),.02);y[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None];place(a,y,FS)
    a=addwind(a,common+[(TB-.25,.4),(TB,1),(E-.2,1),(E+.3,0)])
    write('Variante 4 legendaire 16-9 montage v3.mp4',fr,a,E)
if 'med' in var:
    MD=vread('med2_kling.mp4');MA=aread('med2_kling.mp4')*0.55
    fr=MON[:114]+MD;TBm=len(fr)/24;last=MD[-1]
    fr+=[last]*6+zoom(last,(1030,610),(960,560),1.6);E=len(fr)/24
    GREY=(200,200,195);fr+=flash(fr[-1],'cards_med.png',GREY,(225,225,225))
    a=np.zeros((int(TBm*SR)+SR,2),np.float32)
    place(a,fades(seg(M,0,4.75)),0);place(a,fades(MA[:int(73/24*SR)]),4.75)
    P=fades(seg(M,10.2083))
    # éclair terne : à partir de l'éclair, passe-bas 900 Hz et 45 %
    import scipy.signal as ss
    i0=int(0.68*SR);b,a2=ss.butter(4,900/(SR/2));tail=ss.lfilter(b,a2,P[i0:],axis=0).astype(np.float32)*0.45
    r=np.linspace(0,1,int(.03*SR))[:,None];P[i0:i0+len(r)]=P[i0:i0+len(r)]*(1-r)+tail[:len(r)]*r;P[i0+len(r):]=tail[len(r):]
    place(a,P,TBm)
    a=addwind(a,common+[(TBm-.2,.4),(TBm,1),(E-.2,1),(E+.3,0)])
    write('Variante 0 mediocre 16-9 montage v3.mp4',fr,a,E)
if 'epl' in var:
    EK=vread('el_kling.mp4');EA=aread('EL A son cale sur la vague.mp4');LV=aread('legendaire_vertical.mp4')
    fr=BASE+MON[172:245];T2=len(fr)/24;fr+=EK[1:];last=fr[-1];FS=len(fr)/24
    fr+=[last]*6+zoom(last,(1430,650),(1150,560),1.6);E=len(fr)/24
    fr+=flash(fr[-1],'cards_epl.png',ORANGE,WHITE)
    a=base_audio();place(a,fades(seg(M,7.1667,10.2083)),TB)
    x=seg(EA,1/24);x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];place(a,x,T2)
    y=fades(seg(LV,10.75),.02);y[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None];place(a,y,FS)
    a=addwind(a,common+[(TB+3.0,.4),(T2,1),(E-.2,1),(E+.3,0)])
    write('Variante 5 epique legendaire 16-9 montage v3.mp4',fr,a,E)
if 'bt4' in var:
    BK=vread('bz_kling.mp4');BA=aread('bz_kling.mp4')
    fr=BASE+MON[172:245];T2=len(fr)/24;fr+=BK[1:];last=fr[-1];FS=len(fr)/24
    fr+=[last]*6+zoom(last,(1170,620),(1060,560),1.6);E=len(fr)/24
    fr+=flash(fr[-1],'cards_bt4.png',GOLD,WHITE)
    a=base_audio();place(a,fades(seg(M,7.1667,10.2083)),TB)
    x=seg(BA,1/24);x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];place(a,x,T2)
    place(a,fades(seg(M,10.2083)),FS)
    a=addwind(a,common+[(TB+3.0,.4),(T2,1),(E-.2,1),(E+.3,0)])
    write('Variante 6 appat blizzard 16-9 montage v3.mp4',fr,a,E)
if 'btl' in var:
    FK=vread('fl_kling.mp4');FA=aread('fl_kling.mp4')
    fr=BASE+FK[1:];last=fr[-1];FS=len(fr)/24
    fr+=[last]*6+zoom(last,(830,640),(960,560),1.6);E=len(fr)/24
    fr+=flash(fr[-1],'cards_btl.png',GOLD,WHITE)
    a=base_audio();x=seg(FA,1/24);x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];place(a,x,TB)
    place(a,fades(seg(M,10.2083)),FS)
    a=addwind(a,common+[(TB-.25,.4),(TB,1),(E-.2,1),(E+.3,0)])
    write('Variante 7 faux legendaire 16-9 montage v3.mp4',fr,a,E)
