import json,re
exec(open('build.py').read())
from playwright.sync_api import sync_playwright
import io
D='/home/claude/nuzlol---arena/img/renc/arme/';import os;os.makedirs(D,exist_ok=True)
Z=2;out=[]
def paste(items,b,name):
    x0,y0,x1,y1=b;S=Image.new('RGBA',(round((x1-x0)*Z),round((y1-y0)*Z)))
    for f,x,y,w,h in items:
        q=Image.open(f'p-{f}.png').convert('RGBA').resize((round(w*Z),round(h*Z)),Image.LANCZOS);S.alpha_composite(q,(round((x-x0)*Z),round((y-y0)*Z)))
    S.save(D+name+'.webp',quality=90,alpha_quality=95,method=6)
r=lambda v:round(v,1)
with sync_playwright() as pw:
    b=pw.chromium.launch();g=b.new_page(viewport={'width':300,'height':300},device_scale_factor=2)
    for n,f,x,row,k,(w,h),ax,dy,(ty,*a) in W:
        y=RL[row];o=7 if row else 0;X=x-ax*k;Y=y+20+dy+o;it=[(f,X,Y,w*k,h*k)];bb=[X,Y,X+w*k,Y+h*k];N=[];ch=0
        if n=='Tireur':
            q=.44;it.append(('carquois',1034-73*q,y+16,146*q,395*q));bb=[min(bb[0],1034-73*q),min(bb[1],y+16),1034+73*q,max(bb[3],y+16+395*q)]
            N=[[1034-56*q,y+16+155*q],[1034+57*q,y+16+155*q]]
        if n=='Tank':pass
        elif ty=='griffe':N+=[[X+p*k,Y+a[1]*k+4] for p in a[0]]
        else:
            nx,ny=x+6,y+35+o;N=[[nx,ny]];s=''.join(chain(nx,ny,X+p*k,Y+q_*k) for p,q_ in a[0]);cx0=X-6;cy0=ny-6;cw=w*k+12;chh=max(Y+q_*k for p,q_ in a[0])-ny+14
            g.set_content(f'<style>body{{margin:0;background:transparent}}</style><svg width="{cw}" height="{chh}" viewBox="{cx0} {cy0} {cw} {chh}" style="display:block">{s}</svg>');im=Image.open(io.BytesIO(g.screenshot(omit_background=True,clip=dict(x=0,y=0,width=round(cw),height=round(chh)))));im.save(D+f'chaine-{f}.webp',quality=90);ch=[r(cx0),r(cy0),round(cw),round(chh)]
        name={'arc':'tireur'}.get(f,f);paste(it,bb,name);m=M[n]
        out.append([n,name,[r(bb[0]),r(bb[1]),r(bb[2]-bb[0]),r(bb[3]-bb[1])],[[r(p),r(q)] for p,q in N],ch,[r(m['px']),r(m['py'])],[r(m['mid']),round(1+m['k'],2),r(m['sy'])]])
    m=M['Enclume'];h=eh*(170/ew);paste([('enclume',635,574-h,170,h)],[635,574-h,805,574],'enclume')
    out.append(['Enclume','enclume',[635,r(574-h),170,r(h)],[],0,[720,622],[574,1.2,0]])
Image.open('p-marteau.png').resize((444,214),Image.LANCZOS).save(D+'marteau.webp',quality=90)
Image.open('p-clou1.png').save(D+'clou.webp',quality=92)
Image.open('fond.jpg').convert('RGB').save(D+'../armurerie.webp',quality=88,method=6)
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'));print(json.dumps(out,ensure_ascii=False))
