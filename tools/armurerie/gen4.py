import random,sys
from playwright.sync_api import sync_playwright
R='file:///home/claude/nuzlol---arena/img/';F='file:///tmp/w/f/'
random.seed(4)
def bricks():
    o=[];y=-10;r=0
    while y<820:
        h=54;x=-60-(r%2)*48
        while x<1500:
            w=random.choice([84,98,112,126]);t=random.uniform(-9,9);c=[int(v+t) for v in(74,66,60)]
            o.append(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="5" fill="rgb({c[0]},{c[1]},{c[2]})"/><path d="M{x+6} {y+5}h{w-12}" stroke="#A3917B" stroke-opacity=".32" stroke-width="2.5"/><path d="M{x+6} {y+h-5}h{w-12}" stroke="#17120f" stroke-opacity=".5" stroke-width="3"/>')
            x+=w
        y+=h;r+=1
    return ''.join(o)
def rack(x):
    w=470;o=f'<rect x="{x-12}" y="140" width="{w+24}" height="438" rx="8" fill="#0c0806" opacity=".55"/>'
    for i in range(7):
        c=random.choice(['#4a2f1c','#523520','#442a18','#4d321f']);X=x+i*w/7
        o+=f'<rect x="{X}" y="138" width="{w/7-3}" height="428" fill="{c}"/><path d="M{X+18} 140q6 200 -4 424M{X+44} 140q-5 210 5 424" stroke="#24150b" stroke-opacity=".55" stroke-width="2" fill="none"/>'
    for y in(130,346,560):
        o+=f'<rect x="{x-16}" y="{y}" width="{w+32}" height="20" rx="4" fill="#2b2a2c"/><path d="M{x-14} {y+3}h{w+28}" stroke="#8b7a55" stroke-opacity=".7" stroke-width="2"/>'
        for k in(0,.5,1):o+=f'<circle cx="{x+k*w}" cy="{y+10}" r="6" fill="#B08D4C" stroke="#3a2a10" stroke-width="2"/>'
    return o
BG=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 810" width="100%" height="100%" style="position:absolute;inset:0"><defs>
<filter id="t"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="4" seed="3"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .9 .6 0 0 -.55"/></filter>
<radialGradient id="fo" cx="720" cy="430" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ff9a3c" stop-opacity=".62"/><stop offset=".45" stop-color="#e06a1c" stop-opacity=".2"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<radialGradient id="vg" cx=".5" cy=".5" r=".75"><stop offset=".45" stop-color="#05070f" stop-opacity="0"/><stop offset="1" stop-color="#05070f" stop-opacity=".88"/></radialGradient>
<radialGradient id="fi" cx=".5" cy="1" r="1"><stop offset="0" stop-color="#FFE9A8"/><stop offset=".35" stop-color="#FF9E36"/><stop offset=".8" stop-color="#8f2f0c"/><stop offset="1" stop-color="#2a0d06"/></radialGradient><filter id="b"><feGaussianBlur stdDeviation="7"/></filter></defs>
<rect width="1440" height="810" fill="#1c1613"/>{bricks()}<rect width="1440" height="810" filter="url(#t)"/>
<path d="M0 640h1440v170H0z" fill="#2a221d"/>{''.join(f'<path d="M{720+(i-6)*150} 640L{720+(i-6)*330} 810" stroke="#0e0a08" stroke-width="4"/>' for i in range(13))}<path d="M0 640h1440M0 700h1440" stroke="#0e0a08" stroke-width="5"/>
<g transform="translate(0 18)">{rack(96)}{rack(874)}</g>
<path d="M580 640V300a140 140 0 0 1 280 0V640z" fill="#5c5046" stroke="#16110e" stroke-width="5"/><path d="M618 610V306a102 102 0 0 1 204 0V610z" fill="#120806" stroke="#C8A85A" stroke-width="4"/><path d="M624 608V308a96 96 0 0 1 192 0V608z" fill="url(#fi)" opacity=".85"/>
<g filter="url(#b)"><path d="M640 600q-6-90 34-130q-6 50 20 60q-4-110 40-170q-4 90 26 110q14-30 10-60q46 80 24 190z" fill="#FFB347"/><path d="M676 604q-4-60 26-92q6 40 20 20q8-50 14-80q24 70 26 152z" fill="#FFF0BE"/></g>
<rect x="636" y="566" width="168" height="84" rx="8" fill="#3b2616" stroke="#140c06" stroke-width="4"/><path d="M640 586h160M640 628h160" stroke="#77736d" stroke-width="7"/>
<rect width="1440" height="810" fill="url(#fo)"/><rect width="1440" height="810" fill="url(#vg)"/></svg>'''

P='file:///tmp/w/arm/p-';RL=(148,364)
G='<linearGradient id="cu" x1="0" x2="1"><stop offset="0" stop-color="#5a3318"/><stop offset=".35" stop-color="#94602f"/><stop offset="1" stop-color="#3c2110"/></linearGradient><linearGradient id="or" x1="0" x2="1"><stop offset="0" stop-color="#8f6c28"/><stop offset=".35" stop-color="#F0D58A"/><stop offset="1" stop-color="#7b5a20"/></linearGradient><linearGradient id="ir" x1="0" x2="1"><stop offset="0" stop-color="#8f8b86"/><stop offset=".35" stop-color="#5a5754"/><stop offset="1" stop-color="#232226"/></linearGradient><filter id="sh" x="-40%" y="-40%" width="180%" height="190%"><feDropShadow dx="7" dy="9" stdDeviation="5" flood-color="#000" flood-opacity=".7"/></filter><filter id="gl" x="-80%" y="-80%" width="260%" height="260%"><feDropShadow dx="0" dy="0" stdDeviation="7" flood-color="#FFE2A0"/><feDropShadow dx="0" dy="0" stdDeviation="20" flood-color="#F5B544"/><feDropShadow dx="0" dy="26" stdDeviation="11" flood-color="#000" flood-opacity=".8"/></filter>'
def peg(x,y): # griffe de fer : passe sous la pièce et remonte devant
    return f'<g filter="url(#sh)"><rect x="{x-6}" y="{y-15}" width="12" height="25" rx="5.5" fill="url(#ir)" stroke="#141315" stroke-width="2"/><path d="M{x-2.5} {y-11}v15" stroke="#c9c4bb" stroke-opacity=".7" stroke-width="2" stroke-linecap="round"/></g>'
def plate(x,y,w): # platine vissée sur la barre
    return f'<path d="M{x-w/2} {y+4}h{w}v26q0 8 -8 8h-{w-16}q-8 0 -8 -8z" fill="#2f2e31" stroke="#121113" stroke-width="2"/><circle cx="{x-w/2+9}" cy="{y+22}" r="3.6" fill="#B08D4C"/><circle cx="{x+w/2-9}" cy="{y+22}" r="3.6" fill="#B08D4C"/>'
def arm(x,y0,xs,y1): # tiges de fer de la barre jusqu'aux griffes
    return ''.join(f'<path d="M{a} {y0+14}V{y1+4}" stroke="#141315" stroke-width="11" stroke-linecap="round"/><path d="M{a} {y0+14}V{y1+4}" stroke="#4d4b4c" stroke-width="7" stroke-linecap="round"/><path d="M{a-2} {y0+16}V{y1}" stroke="#8f8b86" stroke-opacity=".6" stroke-width="1.6"/>' for a in xs)
def clou(x,y,r=7.5): # clou forgé planté dans le bois : petite fente, ombre, tige courte, tête martelée
    return (f'<ellipse cx="{x+6}" cy="{y+8}" rx="{r+1}" ry="{r-1}" fill="#000" opacity=".5"/><path d="M{x-2.6} {y}l3 5h5l-.5 -6z" fill="#3a3838"/>'
    f'<path d="M{x-r} {y-1.5}L{x-r*.55} {y-r*.9}L{x+r*.3} {y-r}L{x+r*.95} {y-r*.45}L{x+r} {y+r*.4}L{x+r*.4} {y+r*.95}L{x-r*.5} {y+r*.9}L{x-r*.98} {y+r*.35}z" fill="url(#ir)" stroke="#131214" stroke-width="2"/>'
    f'<path d="M{x-r*.6} {y-r*.35}L{x-r*.1} {y-r*.65}L{x+r*.3} {y-r*.3}" stroke="#e2ddd3" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none" opacity=".85"/>')
def chain(x,y,X,Y):
    n=max(2,round(((X-x)**2+(Y-y)**2)**.5/9));import math;A=math.degrees(math.atan2(Y-y,X-x));o=''
    for k in range(n):
        t=(k+.5)/n;o+=f'<ellipse cx="{x+(X-x)*t}" cy="{y+(Y-y)*t}" rx="6.4" ry="{3.8 if k%2 else 1.8}" transform="rotate({A} {x+(X-x)*t} {y+(Y-y)*t})" fill="none" stroke="#1a1512" stroke-width="4.6"/><ellipse cx="{x+(X-x)*t}" cy="{y+(Y-y)*t}" rx="6.4" ry="{3.8 if k%2 else 1.8}" transform="rotate({A} {x+(X-x)*t} {y+(Y-y)*t})" fill="none" stroke="#B9974F" stroke-width="2.4"/>'
    return o
# nom, fichier, colonne, rangée, échelle, taille, point d'axe x, haut y sous la barre, attache
W=[('AP','ap',213,0,.55,(115,292),64,16,('griffe',(34,82),108)),('Tank','tank',449,0,.6,(207,250),104,22,('griffe',(38,170),188)),('Bruiser','bruiser',213,1,.56,(165,287),70,14,('griffe',(36,106),108)),('Létalité','letalite',449,1,.52,(109,314),55,12,('griffe',(24,86),128)),
('Tireur','arc',953,0,.5,(92,336),46,10,('griffe',(46,),52)),('On-hit','onhit',1227,0,.52,(158,250),88,44,('chaine',((82,14),(136,14)))),('AD','ad',991,1,.5,(141,342),71,10,('griffe',(30,112),124)),('Support','support',1227,1,.6,(250,170),125,58,('chaine',((66,62),(186,62))))]
def carquois(x,y,clous=True):
    # carquois en cuir cerclé d'or, trois flèches (plumes de la flèche d'origine)
    pl=''.join(f'<g transform="translate({x+dx} {y+44}) rotate({r})"><rect x="-2.6" y="-14" width="5.2" height="34" fill="#8a6238" stroke="#2a170a" stroke-width="1.4"/><image href="{P}plume.png" x="-14" y="{-44-u}" width="28" height="34"/></g>' for dx,r,u in((-13,-9,0),(13,9,0),(0,0,7)))
    b=f'''<g filter="url(#sh)">{pl}<path d="M{x-25} {y+44}L{x-17} {y+160}q17 12 34 0L{x+25} {y+44}z" fill="url(#cu)" stroke="#24140a" stroke-width="3"/>
    <path d="M{x-8} {y+62}L{x-5} {y+146}M{x+10} {y+62}L{x+7} {y+146}" stroke="#d9a468" stroke-opacity=".55" stroke-width="1.6" stroke-dasharray="5 4"/>
    <path d="M{x-29} {y+40}q29 11 58 0v13q-29 11 -58 0z" fill="url(#or)" stroke="#2a1c0a" stroke-width="2.4"/><path d="M{x-20.5} {y+104}q20.500 9 41 0v9q-20 9 -40 0z" fill="url(#or)" stroke="#2a1c0a" stroke-width="2"/><path d="M{x-18} {y+148}q18 9 36 0l-1.500 14q-16.500 11 -33 0z" fill="url(#or)" stroke="#2a1c0a" stroke-width="2.4"/>
    <path d="M{x} {y+72}l8 12l-8 12l-8 -12z" fill="#26406f" stroke="#C8A85A" stroke-width="2.4"/><path d="M{x-3} {y+81}l3 -5l3 5" stroke="#9db8e6" stroke-width="1.6" fill="none"/></g>'''
    return b,(clou(x-25,y+62,6.5)+clou(x+25,y+62,6.5))
def armes(sel,ph):
    back=mid=top=''
    for n,f,x,row,k,(w,h),ax,dy,(ty,*a) in W:
        y=RL[row];X=x-ax*k;xp=991 if n=='Tireur' else x;Y=y+20+dy+(7 if row else 0);on=n==sel;px=lambda p:X+p*k;py=lambda q:Y+q*k;b=fr=''
        if ty=='griffe':
            fr=''.join(clou(px(p),py(a[1])+4) for p in a[0])
        elif ty=='sangle':
            b=plate(x,y,54)
            for q in a[0]:
                v=py(q);b+=f'<rect x="{x-34}" y="{v-9}" width="68" height="18" rx="4" fill="#1d120a"/>';fr+=f'<g filter="url(#sh)"><path d="M{x-32} {v-8}q32 -9 64 0v15q-32 -9 -64 0z" fill="#7a4a26" stroke="#2a170a" stroke-width="2"/><path d="M{x-28} {v-4}q28 -8 56 0" stroke="#b98350" stroke-width="1.6" stroke-dasharray="4 3" fill="none"/></g><circle cx="{x-27}" cy="{v}" r="4.2" fill="#C8A85A" stroke="#2a170a" stroke-width="1.5"/><circle cx="{x+27}" cy="{v}" r="4.2" fill="#C8A85A" stroke="#2a170a" stroke-width="1.5"/>'
        elif ty=='lien':
            fr=clou(x+4,y+36+(7 if row else 0));b=''.join(f'<path d="M{x+4} {y+36+(7 if row else 0)}L{px(p)} {py(q)+8}" stroke="#2a170a" stroke-width="11" stroke-linecap="round"/><path d="M{x+4} {y+36+(7 if row else 0)}L{px(p)} {py(q)+8}" stroke="#7a4a26" stroke-width="7" stroke-linecap="round"/>' for p,q in a[0])
        else:
            fr=clou(x+6,y+35+(7 if row else 0))
            ch=''.join(chain(x+6,y+35+(7 if row else 0),px(p),py(q)) for p,q in a[0]);b+=ch
        cq=carquois(1034,y+22) if n=='Tireur' else ('','')
        dim=' style="filter:brightness(.5) saturate(.8)"' if sel and not on else ''
        im=lambda e:f'<image href="{P}{f}.png" x="{X}" y="{Y}" width="{w*k}" height="{h*k}" {e}/>'
        pl=lambda hi:f'<g><rect x="{xp-64}" y="{y+210}" width="128" height="32" rx="3" fill="{"#E3C06C" if hi else "#17110a"}" stroke="{"#FFE9B0" if hi else "#8d7338"}" stroke-width="1.6"/><text x="{xp}" y="{y+(233 if ph else 232)}" text-anchor="middle" font-family="Cinzel" font-weight="700" font-size="{22 if ph else 19}" fill="{"#1B1405" if hi else "#E6CB86"}">{n}</text></g>'
        if on:
            back+=f'<g>{fr}</g>'
            top+=pl(1)
            cx,cy=x,Y+h*k/2;mid+=f'<g transform="translate({cx} {cy-4}) rotate(-7) scale(1.22) translate({-cx} {-cy})">{im(chr(102)+'ilter="url(#gl)"')}</g>'
            if n=='Tireur': back+=cq[1];mid+=f'<g transform="rotate(6 1034 260)">{cq[0].replace("url(#sh)","url(#gl)",1)}</g>'
        else: back+=f'<g{dim}>{b}{im(chr(102)+'ilter="url(#sh)"')}{fr}{cq[0]}{cq[1]}</g>';top+=f'<g{dim}>{pl(0)}</g>'
    return f'<svg viewBox="0 0 1440 810" style="position:absolute;inset:0;width:100%;height:100%"><defs>{G}</defs>{back}{mid}{top}</svg>'
def html(sel,ph):
    a=armes(sel,ph)
    for n,f,x,y in [('Enclume','enclume',720,504)]:
        z=172
        a+=f'<button class="w{" on" if n==sel else (" off" if sel else "")}{" en" if n=="Enclume" else ""}" style="left:{x/14.4}%;top:{y/8.1}%;--z:{z}"><img src="{R}build/{f}.webp"><b>{n}</b></button>'
    return f'''<meta charset=utf8><style>@font-face{{font-family:Cinzel;font-weight:700;src:url({F}x_fontsource-cinzel-5.3.1.tgz/package/files/cinzel-latin-700-normal.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;background:#070B13;overflow:hidden}}.rc{{--u:calc(max(100vw,177.78vh)/1440);--b:calc(min(100vw,205vh)/1440);position:relative;width:100vw;height:100vh;overflow:hidden}}
.s{{position:absolute;left:50%;top:50%;width:calc(1440*var(--u));height:calc(810*var(--u));transform:translate(-50%,-50%)}}
h2{{position:absolute;top:calc({10 if ph else 18}*var(--u));left:0;right:0;margin:0;text-align:center;font:700 calc(40*var(--u))/1.35 Cinzel;color:#F3EAD6;text-shadow:0 2px 12px #000,0 0 30px #000;z-index:3}}
.v{{position:absolute;inset:0;background:linear-gradient(rgba(5,8,16,.72),transparent 19%,transparent 72%,rgba(5,8,16,.85) 94%)}}
.w{{position:absolute;transform:translate(-50%,-50%);border:0;background:none;padding:0;display:grid;justify-items:center}}.w img{{width:calc(var(--z)*var(--u));height:calc(var(--z)*var(--u));filter:drop-shadow(0 calc(10*var(--u)) calc(7*var(--u)) rgba(0,0,0,.75))}}
.w b{{position:relative;z-index:1;margin-top:calc(-2*var(--u));min-width:calc(126*var(--u));padding:calc(4*var(--u)) calc(14*var(--u));font:700 calc({22 if ph else 19}*var(--u))/1.25 Cinzel;color:#E6CB86;background:linear-gradient(#2a2114,#15100a);border:1px solid #8d7338;border-radius:3px;box-shadow:0 2px 6px #000a}}
.off{{filter:brightness(.55) saturate(.8)}}.on{{z-index:2}}.on img{{transform:translateY(calc(-8*var(--u))) scale(1.2);filter:drop-shadow(0 0 calc(10*var(--u)) #FFE2A0) drop-shadow(0 0 calc(26*var(--u)) #F5B544) drop-shadow(0 calc(26*var(--u)) calc(14*var(--u)) rgba(0,0,0,.8))}}.on b{{color:#1B1405;background:linear-gradient(#F3DE9F,#C8A048);border-color:#FFE9B0}}
.a{{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(24*var(--b));width:calc(1300*var(--b));display:grid;grid-template-columns:1fr 1fr;gap:calc(14*var(--b));z-index:3}}.a button{{height:calc(58*var(--b));border-radius:calc(10*var(--b));font:700 calc({23 if ph else 20}*var(--b)) Cinzel}}
.g{{border:1px solid #F3DE9F;background:linear-gradient(#F0D896,#C39A41);color:#1B1405;box-shadow:0 0 24px rgba(230,190,90,.35)}}.g.d{{background:#24242a;color:#7d7868;border-color:#3a3a40;box-shadow:none}}.n{{background:rgba(10,13,24,.86);color:#E3DAC2;border:1.5px solid rgba(200,168,90,.55)}}
</style><div class=rc><div class=s>{BG}{a}</div><div class=v></div><h2>Choisis ton arme</h2><div class=a><button class="g{'' if sel else ' d'}">{'Prendre '+sel if sel else 'Prendre'}</button><button class=n>Annuler</button></div></div>'''
with sync_playwright() as p:
    b=p.chromium.launch()
    for k,sel,w,h,d,ph in(('pc-1',None,1600,900,1,0),('pc-2','Tireur',1600,900,1,0),('tel-1',None,1280,576,1.364,1),('tel-2','Tank',1280,576,1.364,1)):
        open(k+'.html','w').write(html(sel,ph));g=b.new_page(viewport={'width':w,'height':h},device_scale_factor=d);g.goto(f'file:///tmp/w/arm/{k}.html');g.wait_for_timeout(500);g.screenshot(path=f'armurerie-{k}.png')
from PIL import Image
S=Image.new('RGB',(1610,1300),'white')
for i,k in enumerate(('pc-1','pc-2','tel-1','tel-2')):S.paste(Image.open(f'armurerie-{k}.png').convert('RGB').resize((800,450 if i<2 else 360)),((i%2)*810,(i//2)*460))
S.crop((0,0,1610,830)).save('/tmp/w/arm.png')
