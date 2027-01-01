# images + sons du jeu -> video. python3 montage.py sortie.mp4 NOM...
import sys,json,subprocess,os
O=os.environ.get('NZSHOTS','/tmp/vic');S=os.path.dirname(os.path.abspath(__file__))+'/../../snd/';P=[]
for V in sys.argv[2:]:
    n,l,v0=json.load(open(f'{O}/{V}.json'));l=[z for z in l if not z[0].startswith('evo:')];d=n/30;inp=['-framerate','30','-i',f'{O}/{V}/%04d.jpg','-stream_loop','-1','-i',S+'amb.mp3'];f=[f'[1:a]atrim=0:{d},volume=0.3[m0]'];k=['[m0]']
    for i,(s,t) in enumerate(l):q=os.environ.get('PISTE','')+'/'+s+'.mp3';inp+=['-i',q if os.path.exists(q) else S+s+'.mp3'];f.append(f'[{i+2}:a]aformat=channel_layouts=stereo,adelay={max(0,int(t-v0))}:all=1[s{i}]');k.append(f'[s{i}]')
    f.append(''.join(k)+f'amix=inputs={len(k)}:normalize=0:duration=longest,atrim=0:{d},alimiter=limit=0.95:level=0,afade=t=out:st={d-.5}:d=0.5,aformat=sample_rates=44100:channel_layouts=stereo[a]')
    subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-r','30','-c:v','libx264','-crf','18','-preset','medium','-vf','scale=out_range=tv,format=yuv420p','-c:a','aac','-b:a','160k','-t',str(d),f'{O}/{V}.mp4'],check=True);P.append(f'{O}/{V}.mp4')
open(O+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in P));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',O+'/l.txt','-c','copy','-movflags','+faststart',sys.argv[1]],check=True)
