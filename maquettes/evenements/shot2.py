import sys;sys.path.insert(0,'/home/claude/nuzlol---arena/tests')
from playwright.sync_api import sync_playwright
import srv,http.server
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
srv.serve()
O='/home/claude/maq/ev/'
T=['Ahri','Garen','Jinx','Lux']
log=[]
for i in range(1,4):
    log.append({'c':T[i%4],'r':'V','t':'16/12 20:%02d'%i,'h':i,'sk':0})
    if i==3: log.append({'c':'Lux','r':'C','t':'x','h':3})
log.reverse()
R={'n':8,'start':'x','team':['Ahri','Garen','Lux'],'dead':[],'active':'Ahri','wins':3,'losses':0,'caps':1,'log':log,'build':{'Ahri':'AP','Garen':'Bruiser','Lux':'AP'},'rerolls':1,'top1':0}
JS=open(O+'mq.js').read()
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(service_workers='block',viewport={'width':360,'height':740},device_scale_factor=2,has_touch=True);srv.routes(ctx)
    ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')");ctx.add_init_script(JS)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html')
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",R);pg.reload();pg.wait_for_timeout(800)
    pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true);MQres('A',[['relance',1],['bouclier',1]])")
    S=lambda n:(pg.wait_for_timeout(450),pg.screenshot(path=O+n+'.png'))
    for k in ('mentor','brouillard','voyageur'):
        pg.evaluate("k=>MQreveal(k,4)",k);S('rev_'+k)
    pg.evaluate("document.getElementById('ov').hidden=true");pg.click('#cur');pg.wait_for_timeout(300);pg.evaluate("MQband('mentor')");S('band_mentor')
    pg.evaluate("document.getElementById('ov').hidden=true");pg.click('#cur');pg.wait_for_timeout(300);pg.evaluate("MQband('brouillard');MQfog('Garen')");S('band_brouillard')
    pg.evaluate("document.getElementById('ov').hidden=true")
    pg.evaluate("chooser({title:'Le voyageur',head:'<p class=\"stp\" style=\"color:#BFD6F2\">Choisis son champion</p>',ids:['Thresh','Yasuo','Ezreal'],builds:{Thresh:'Tank',Yasuo:'Bruiser',Ezreal:'Tireur'},ok:'Suivant',okId:'vOk',dismiss:true,onOk:()=>{}})")
    pg.wait_for_timeout(500);pg.click('.cw >> nth=1');pg.evaluate("(()=>{const sb=document.querySelector('#ovBody .selbar');const g=document.createElement('button');g.className='ghost';g.textContent='Refuser';sb.prepend(g)})()");S('voy_1')
    print(pg.evaluate('[typeof img, typeof chooser, typeof window.img]'));pg.evaluate("MQvoy2(['Ahri','Garen','Lux'],'Yasuo','Garen')");S('voy_2')
    print(errs);b.close()
