# Ajoute l'ambiance et les sons du jeu aux films de film_arene.py (à lancer dans le dossier de sortie NZSHOTS)
import json,subprocess,os
S=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'snd/')
for x in 'abc':
    n,l,v0=json.load(open(f'film_{x}.json'));l=[z for z in l if os.path.exists(S+z[0]+'.mp3')];d=n/30;inp=['-i',f'film_{x}.mp4','-stream_loop','-1','-i',S+'amb.mp3'];f=[f'[1:a]atrim=0:{d},volume=0.35[m0]'];k=['[m0]']
    for i,(s,t) in enumerate(l):
        inp+=['-i',S+s+'.mp3'];ms=max(0,int(t-v0));f.append(f'[{i+2}:a]atrim=0:9,volume={.25 if s=="vent" else 1},adelay={ms}:all=1[s{i}]');k.append(f'[s{i}]')
    f.append(''.join(k)+f'amix=inputs={len(k)}:normalize=0:duration=longest,atrim=0:{d},afade=t=out:st={d-.5}:d=0.5,aresample=44100,aformat=channel_layouts=stereo[a]')
    subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t',str(d),f's_{x}.mp4'],check=True)
open('l.txt','w').write(''.join(f"file 's_{x}.mp4'\n" for x in 'abc'))
subprocess.run('ffmpeg -y -loglevel error -f concat -i l.txt -c copy -movflags +faststart "Entree-arene-animee.mp4"',shell=True,check=True)
