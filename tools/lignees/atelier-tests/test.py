import http.server,functools,threading,socketserver,json
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
socketserver.TCPServer.allow_reuse_address=True
S=socketserver.ThreadingTCPServer(('127.0.0.1',8790),functools.partial(H,directory='/tmp/at'));threading.Thread(target=S.serve_forever,daemon=True).start()
V=[{"s":[6,66,14],"e":"feu"},{"s":[3,97,-1],"e":"feu"},{"s":[4,28,16],"e":"etoiles","n":"Lignée du chant"},{"s":[5,85,86],"e":"victoire"}]
ok=0
def chk(b,t):
    global ok;ok+=bool(b);print('OK ' if b else 'ECHEC',t)
with sync_playwright() as p:
    b=p.chromium.launch()
    for m,w,h,t in (('pc',1440,900,False),('tel',393,851,True),('petit',360,740,True)):
        c=b.new_context(viewport={'width':w,'height':h},has_touch=t,is_mobile=t,device_scale_factor=2 if t else 1);pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.goto('http://127.0.0.1:8790/')
        pg.evaluate("v=>{localStorage.setItem('lignees',JSON.stringify({Ahri:{l:v,ok:true,note:'',t:1}}));localStorage.setItem('lignees-cur','1')}",V);pg.reload();pg.wait_for_selector('.dep');pg.wait_for_timeout(500)
        N=lambda:[x.strip() for x in pg.locator('.nm').all_inner_texts()];st=lambda:pg.evaluate("JSON.parse(localStorage.lignees).Ahri")
        n0=N();chk(n0==['Lignée des flammes','Lignée des braises','Lignée du chant','Lignée des champions'],f'{m} départ {n0}')
        chk(pg.locator('[data-w="0,-1"]').is_disabled() and pg.locator('[data-w="3,4"]').is_disabled(),m+' bouts bloqués')
        z=pg.evaluate("()=>[...document.querySelectorAll('.dep .bt')].map(e=>{const r=e.getBoundingClientRect();return [r.left>=0&&r.right<=innerWidth,Math.round(r.width),Math.round(r.height)]})");chk(all(x[0] and x[1]>=36 and x[2]>=44 for x in z) and pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'{m} tailles {z[0]}')
        pg.screenshot(path=f'/tmp/att/{m}-avant.png')
        (pg.tap if t else pg.click)('[data-w="0,1"]');pg.wait_for_timeout(400);n1=N();chk(n1==[n0[1],n0[0],n0[2],n0[3]] and st()['ok'] is True and st()['l'][1]['s']==V[0]['s'],f'{m} à droite, noms gardés, validé {n1}')
        pg.click('[data-w="1,2"]');pg.wait_for_timeout(350);pg.click('[data-w="2,3"]');pg.wait_for_timeout(350);n2=N();chk(n2==[n0[1],n0[2],n0[3],n0[0]],f'{m} jusqu au bout {n2}');pg.screenshot(path=f'/tmp/att/{m}-apres.png')
        s=st();json.dump(s,open('/tmp/att/etat.json','w'))
        pg.reload();pg.wait_for_selector('.dep');chk(N()==n2,m+' gardé après rechargement')
        for _ in range(3):pg.click('#an');pg.wait_for_timeout(100)
        chk(N()==n0 and [l['s'] for l in st()['l']]==[l['s'] for l in V],m+' annuler x3')
        pg.click('[data-w="1,0"]');pg.wait_for_timeout(350)
        # changer l'élément enlève le nom gardé ; renommer le remplace
        pg.click('.nm >> nth=0');pg.wait_for_selector('#cn');chk('À droite' in pg.inner_text('#dc'),m+' boutons de la fenêtre');pg.fill('#cn','Lignée test');pg.keyboard.press('Enter');pg.wait_for_timeout(200);chk(N()[0]=='Lignée test' and 'na' not in st()['l'][0],m+' renommer')
        pg.click('#dl [data-f]');pg.click('.nm >> nth=1');pg.wait_for_selector('#cn');pg.click('#dl [data-f]')
        pg.locator('.co>div').nth(1).locator('.case').nth(2).click();pg.wait_for_timeout(200);pg.locator('[data-e=glace]').last.click();pg.wait_for_timeout(200);chk(st()['l'][1]['e']=='glace' and pg.evaluate("[...document.querySelectorAll('.nm')][1].innerText").strip()=='Lignée de la glace',m+' élément changé = nom auto suivi '+str(N()))
        chk(not er,f'{m} erreurs {er}');c.close()
    c=b.new_context(viewport={'width':1440,'height':900});pg=c.new_page();pg.goto('http://127.0.0.1:8790/');pg.evaluate("v=>{localStorage.setItem('lignees',JSON.stringify({Ahri:{l:v,ok:true,note:'',t:1}}));localStorage.setItem('lignees-cur','1')}",V[:1]);pg.reload();pg.wait_for_selector('.nm');chk(pg.locator('.dep').count()==0,'une seule lignée : pas de flèches')
    b.close()
