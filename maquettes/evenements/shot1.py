import sys;sys.path.insert(0,'/home/claude/nuzlol---arena/tests');sys.path.insert(0,'/home/claude/maq')
from playwright.sync_api import sync_playwright
import srv,http.server
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
srv.serve()
O='/home/claude/maq/ev/'
T=['Ahri','Garen','Jinx','Lux']
log=[]
for i in range(1,5):
    log.append({'c':T[i%4],'r':'V','t':'16/12 20:%02d'%i,'h':i,'sk':0})
    if i==3: log.append({'c':'Lux','r':'C','t':'x','h':3})
log.reverse()
R={'n':8,'start':'x','team':['Ahri','Garen','Lux'],'dead':[],'active':'Ahri','wins':4,'losses':0,'caps':1,'log':log,'build':{'Ahri':'AP','Garen':'Bruiser','Lux':'AP'},'rerolls':1,'top1':0}
JS=open(O+'mq.js').read()
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(service_workers='block',viewport={'width':360,'height':740},device_scale_factor=2,has_touch=True);srv.routes(ctx)
    ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')");ctx.add_init_script(JS)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html')
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",R);pg.reload();pg.wait_for_timeout(800)
    pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
    pg.evaluate("MQcur('sanc');document.getElementById('cur').scrollIntoView({block:'center'});document.getElementById('mtn').scrollTop-=150")
    pg.wait_for_timeout(200)
    for v in 'AB':
        pg.evaluate("v=>MQres(v,[['relance',2],['bouclier',1],['choix',1]])",v);pg.wait_for_timeout(150);pg.screenshot(path=O+f'sentier_{v}.png')
    pg.evaluate("document.querySelectorAll('.bresA,.bresB').forEach(e=>e.remove())")
    for v in 'AB':
        pg.evaluate("v=>MQsanc(v,['bouclier','grace','etendard'],1)",v);pg.wait_for_timeout(300);pg.screenshot(path=O+f'sanc_{v}.png')
    print(errs)
    b.close()
