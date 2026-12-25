import json
s=open('gen4.py').read().split("def html(")[0];s=s.replace('from playwright.sync_api import sync_playwright','');exec(s)
NC=[0]
def clou(x,y,r=0):
    NC[0]+=1;z=11.5;return f'<ellipse cx="{x+2.8}" cy="{y+4}" rx="5.4" ry="4.4" fill="#000" opacity=".5"/><image href="{P}clou{NC[0]%3}.png" x="{x-z/2}" y="{y-z/2}" width="{z}" height="{z}"/>'
def carquois(x,y):
    k=.44;X=x-73*k;Y=y-6;return f'<image href="{P}carquois.png" x="{X}" y="{Y}" width="{146*k}" height="{395*k}"/>',clou(X+17*k,Y+155*k)+clou(X+130*k,Y+155*k)
RL=(150,364)
rest=nails=pl='';M={}
for n,f,x,row,k,(w,h),ax,dy,(ty,*a) in W:
    y=RL[row];o=(7 if row else 0);X=x-ax*k;Y=y+20+dy+o;px=lambda p:X+p*k;py=lambda q:Y+q*k;xp=991 if n=='Tireur' else x
    im=f'<image href="{P}{f}.png" x="{X}" y="{Y}" width="{w*k}" height="{h*k}"/>';ext=''
    if n=='Tank': N=''
    elif ty=='griffe': N=''.join(clou(px(p),py(a[1])+4) for p in a[0])
    else: N=clou(x+6,y+35+o);ext=''.join(chain(x+6,y+35+o,px(p),py(q)) for p,q in a[0])
    g=ext+im
    if n=='Tireur':
        q,c=carquois(1034,y+22);g+=q.replace(' filter="url(#sh)"','');N+=c
    t0=(Y if ty=='griffe' else y+27+o);t1=max(Y+h*k,(y+16+395*.44) if n=='Tireur' else 0);t0=min(t0,y+16) if n=='Tireur' else t0;kk=min(1.27,194/(t1-t0));M[n]=dict(mid=(t0+t1)/2,k=kk-1,sy=y+125-(t0+t1)/2,f=f,cx=(990 if n=='Tireur' else X+w*k/2),cy=Y+h*k/2,px=xp,py=y+226)
    rest+=f'<g class="w" id="w-{f}"><g class="gl" filter="url(#gl)" opacity="0">{g}</g><g filter="url(#sh)">{g}</g></g>';nails+=f'<g class="n" id="n-{f}">{N}</g>'
k=.86;w,h=247*k,0
from PIL import Image
ew,eh=Image.open('p-enclume.png').size;k=170/ew;X=720-85;Y=574-eh*k
g=f'<image href="{P}enclume.png" x="{X}" y="{Y}" width="170" height="{eh*k}"/>'
rest+=f'<g class="w" id="w-enclume"><g class="gl" filter="url(#gl)" opacity="0">{g}</g><g filter="url(#sh)">{g}</g></g>';M['Enclume']=dict(mid=574,k=.2,sy=0,f='enclume',cx=720,cy=574-eh*k/2,px=720,py=622)
for n,m in M.items():
    pl+=f'<g class="p" id="p-{m["f"]}"><rect x="{m["px"]-64}" y="{m["py"]-16}" width="128" height="32" rx="3" fill="#17110a" stroke="#8d7338" stroke-width="1.6"/><rect class="hi" x="{m["px"]-64}" y="{m["py"]-16}" width="128" height="32" rx="3" fill="#E3C06C" stroke="#FFE9B0" stroke-width="1.6" opacity="0"/><text x="{m["px"]}" y="{m["py"]+6.5}" text-anchor="middle" font-family="Cinzel" font-weight="700" font-size="19" fill="#E6CB86">{n}</text></g>'
k=.45;HAM=f'<g id="ham" opacity="0"><image filter="url(#sh)" href="{P}marteau.png" x="{721-69*k}" y="{470-236*k}" width="{493*k}" height="{238*k}"/></g>'
DEFS=G+'<radialGradient id="fl"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#FFE7A6" stop-opacity=".9"/><stop offset="1" stop-color="#FF9A2E" stop-opacity="0"/></radialGradient>'
open('proto.html','w').write(open('tpl.html').read().replace('@@DEFS',DEFS).replace('@@REST',rest).replace('@@NAILS',nails).replace('@@PL',pl).replace('@@HAM',HAM).replace('@@M',json.dumps(M,ensure_ascii=False)).replace('@@F',F))
