# Captures de la maquette : injecte parcours.css et parcours.js dans index.html (NZFONTS, NZSHOTS ; ONLY=noms)
import sys,os,json
D=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(os.path.dirname(D)));sys.argv=[R+'/tools/captures/inventaire.py'];__file__=sys.argv[0]
exec(open(__file__).read().split("if __name__")[0])
# relecture d'une évolution : une croix permet de sortir avant la fin
PVX='''if(o.re){const b=document.createElement('button');b.className='fx pvq'+(o.k==='leg'?' lg':'');b.id='pvQ';b.setAttribute('aria-label','Fermer');b.innerHTML=pnSv('<path d="M6 6l12 12M18 6L6 18"/>');b.onclick=()=>{SFX.tap();N&&(N.coupe(),setTimeout(N.libere,50));o.re()};st.insertBefore(b,st.lastChild)}'''
LJ=json.load(open(R+'/lignees.json'));css=open(D+'/parcours.css').read();js=open(D+'/parcours.js').read()
k=HTML.rindex('</style>');HTML=HTML[:k]+css+HTML[k:]
HTML=HTML.replace('const pnTop=','let pnTop=');HTML=HTML.replace('const pnRew=','let pnRew=');
A1='>Continuer</button>`;\n';assert HTML.count(A1)==1;A3='b.focus({preventScroll:true})};\n    if(!I)';assert HTML.count(A3)==1;HTML=HTML.replace(A3,'(o.re?(b.hidden=true,b.style.display="none",$("pvQ")):b).focus({preventScroll:true})};\n    if(!I)')
A2='const cv=st.firstChild,e=o.x?EVR[o.x]:null;';assert HTML.count(A2)==1;HTML=HTML.replace(A2,A2+PVX)
M2='let PNL=0;function pnAnim';assert M2 in HTML
HTML=HTML.replace(M+'\nwindow.__E=s=>eval(s);',js+'\n'+M+'\nwindow.__E=s=>eval(s);')
T2=['Katarina','Blitzcrank','Corki','Garen','Ahri']
BR='<div class="brand">Nuzlocke Arena</div>';assert BR in HTML;HTML=HTML.replace(BR,'')
def lin(c,i,**b): z=LJ[c]['l'][i];return dict(s=list(z['s']),e=list(z['e']),n=z['n'],**b)
def base():
    r=run(26);noev(r)
    for z in r['log']: z['c']=T2[T.index(z['c'])]
    W={'Katarina':5,'Blitzcrank':7,'Corki':7,'Garen':3,'Ahri':1}
    r.update(team=T2,active='Katarina',build={c:'AP' for c in T2},fz={},pb={c:W[c]-sum(1 for z in r['log'] if z['c']==c and z['r']=='V') for c in T2},
      lin={'Katarina':lin('Katarina',1),'Blitzcrank':lin('Blitzcrank',0),'Corki':lin('Corki',2),'Garen':lin('Garen',0)})
    r['skin']={'Katarina':r['lin']['Katarina']['s'][1],'Blitzcrank':r['lin']['Blitzcrank']['s'][2],'Corki':r['lin']['Corki']['s'][2],'Garen':6}
    r['ux']={'Garen':{'6':['s',0,'acier',3]}};return r
CL='document.querySelector(`%s`).click()'
Q={'montagne':'0','rejoueleg':'evVoir("Blitzcrank").then(()=>'+CL%'.gm[data-g="2"]'+');0','bulle':'openPano("Garen");document.querySelectorAll(".pnk")[3].click()','plein':'evVoir("Katarina").then(()=>'+CL%'[data-v="2"]'+');0','rejoue':'evVoir("Katarina").then(()=>'+CL%'.gm[data-g="2"]'+');0','equipe':'openPano("Katarina");0','heros':'evVoir("Katarina");0','instable':'evVoir("Garen");0','recrue':'evVoir("Ahri");0','legende':'evVoir("Blitzcrank");0','commun':'evVoir("Corki");0','autre':'evVoir("Blitzcrank").then(()=>__pv(8));0'}
only=os.environ.get('ONLY','').split()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for m,(w,h,ph) in {'pc':(1920,1080,0),'tel':(1280,577,1)}.items():
        c=b.new_context(viewport={'width':w,'height':h},service_workers='block');srv.routes(c,evo=True,ph=bool(ph))
        if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e))
        pg.goto('http://127.0.0.1:8765/index.html')
        for t,j in Q.items():
            if only and t not in only: continue
            pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",base());pg.reload();pg.wait_for_timeout(1300)
            pg.evaluate("s=>window.__E(s)",j);pg.wait_for_timeout(9000 if t.startswith('rejoue') else 6500);pg.screenshot(path=f'{OUT}/{m}-{t}.png')
        c.close()
    b.close()
