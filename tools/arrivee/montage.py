# images + sons -> video. python3 montage.py A|B|C sortie.mp4
import sys,json,subprocess,os
O=os.environ.get('NZSHOTS','/tmp/arr');S=os.path.dirname(os.path.abspath(__file__))+'/../../snd/';V,OUT=sys.argv[1:3]
n,l,v0=json.load(open(f'{O}/{V}.json'));d=n/30;inp=['-framerate','30','-i',f'{O}/{V}/%04d.jpg','-stream_loop','-1','-i',S+'amb.mp3'];f=[f'[1:a]atrim=0:{d},volume=0.3[m0]'];k=['[m0]']
for s,t in [z for z in l if z[0]!='vent']:# rafales au hasard : hors sujet ici
    p=f'{O}/{s}.mp3' if s[:4]=='arr-' else O+'/evo.wav' if s[:4]=='evo:' else S+s+'.mp3';a=(t-v0)/1000;i=len(k)
    if not os.path.exists(p):print('manque',s);continue
    inp+=['-i',p];f.append(f'[{i+1}:a]aformat=sample_rates=44100:channel_layouts=stereo,'+(f'atrim=start={-a},asetpts=PTS-STARTPTS' if a<0 else f'adelay={int(a*1000)}:all=1')+f'[s{i}]');k.append(f'[s{i}]');print(s,round(a,2))
f.append(''.join(k)+f'amix=inputs={len(k)}:normalize=0:duration=longest,atrim=0:{d},alimiter=limit=0.95:level=0,afade=t=out:st={d-.5}:d=0.5[a]')
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','libx264','-crf','18','-preset','medium','-vf','scale=out_range=tv,format=yuv420p','-c:a','aac','-b:a','192k','-t',str(d),'-movflags','+faststart',OUT],check=True)
