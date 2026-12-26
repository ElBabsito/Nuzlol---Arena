# Atelier : départ commun. Données réelles (export de la base) ; aucun enregistrement en ligne.
import json,sys,http.server,functools,threading,socketserver
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/mock/at'));U=f'http://127.0.0.1:{S.server_address[1]}/';threading.Thread(target=S.serve_forever,daemon=True).start()
DB=json.load(open('/home/claude/db.json'));IDX={'Ahri':1,'Braum':18,'Corki':24,'Darius':25,'Heimerdinger':44};ok=ko=0
def chk(c,m):
    global ok,ko
    if c:ok+=1
    else:ko+=1;print('ECHEC',m)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for m,w,h in (('pc',1440,900),('pcs',1280,720),('tel',393,851),('petit',360,740),('paysage',873,393)):
        t=m in('tel','petit','paysage');c=b.new_context(viewport={'width':w,'height':h},is_mobile=t,has_touch=t);pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.goto(U)
        def va(ch,d=None):
            pg.evaluate("([k,d,i])=>{localStorage.setItem('lignees',JSON.stringify({[k]:d}));localStorage.setItem('lignees-annuler','[]');localStorage.setItem('muet','1');localStorage.setItem('lignees-cur',i)}",[ch,d or DB[ch],IDX[ch]]);pg.reload();pg.wait_for_selector('.nm');pg.wait_for_timeout(250)
        st=lambda ch:pg.evaluate("c=>JSON.parse(localStorage.lignees)[c]",ch);N=lambda:[x.strip() for x in pg.locator('.nm').all_inner_texts()]
        for ch in ('Darius','Braum','Corki','Heimerdinger'):
            va(ch);chk(pg.locator('.com').count()==1 and pg.locator('.com .case').count()==1,f'{m} {ch} une carte commune');chk({k:v for k,v in st(ch).items()}==DB[ch],f'{m} {ch} choix intacts à l’ouverture')
            chk(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'{m} {ch} largeur')
            z=pg.evaluate("()=>{const R=e=>e.getBoundingClientRect(),c=[...document.querySelectorAll('.co>[data-col]')],b=R(document.querySelector('.com'));const u=R(document.querySelector('.com .une'));return [Math.abs((b.left+b.right)/2-(u.left+u.right)/2)<2,[...document.querySelectorAll('.co .case')].every((e,i,T)=>T.every((f,j)=>{if(i>=j)return true;const a=R(e),d=R(f);return a.right<=d.left+1||d.right<=a.left+1||a.bottom<=d.top+1||d.bottom<=a.top+1}))]}");chk(all(z),f'{m} {ch} place {z}')
            pg.screenshot(path=f'shots/v-{m}-{ch}.png',full_page=t)
        va('Braum');chk(N()==['Lignée des gourmands','Lignée de Noël','Lignée héroïque'],f'{m} Braum côte à côte {N()}')
        pg.click('[data-w="2,1"]');pg.wait_for_timeout(350);chk(N()==['Lignée héroïque','Lignée des gourmands','Lignée de Noël'] and st('Braum')['ok'] is True and [l['s'] for l in st('Braum')['l']]==[[3,51,-1],[24,42,-1],[24,10,-1]],f'{m} groupe déplacé {N()}')
        pg.click('[data-w="1,1"]');pg.wait_for_timeout(350);chk(N()==['Lignée héroïque','Lignée de Noël','Lignée des gourmands'],f'{m} dans le groupe {N()}');pg.click('[data-w="1,-1"]');pg.wait_for_timeout(350);chk(N()[2]=='Lignée héroïque' and pg.locator('[data-w="0,-1"]').is_disabled(),f'{m} groupe à gauche {N()}')
        for _ in range(3):pg.click('#an');pg.wait_for_timeout(80)
        chk([l['s'] for l in st('Braum')['l']]==[l['s'] for l in DB['Braum']['l']],f'{m} annuler')
        va('Darius');pg.click('.com .case');pg.wait_for_timeout(300);Q='#dl' if t else 'aside';chk('Départ commun' in pg.inner_text(Q) and pg.locator(f'{Q} [data-k="1"]').count()==0 and pg.locator(f'{Q} [data-e][aria-pressed=true]').get_attribute('data-e')=='feu',f'{m} panneau')
        pg.click(f'{Q} [data-e=ombre]');pg.wait_for_timeout(150);s=st('Darius')['l'];chk([l.get('ec') for l in s]==[None,'ombre','ombre'] and [l['e'] for l in s]==['ombre','feu','victoire'] and pg.locator(f'{Q} [data-e][aria-pressed=true]').get_attribute('data-e')=='ombre',f'{m} élément commun')
        pg.click(f'{Q} [data-i="3"]');pg.wait_for_timeout(200);s=st('Darius')['l'];chk([l['s'][0] for l in s]==[2,3,3] and 'ec' not in s[1] and pg.locator('.com').count()==1,f'{m} skin changé pour les deux {s}')
        pg.click(f'{Q} [data-sep]');pg.wait_for_timeout(200);s=st('Darius')['l'];chk([l['s'][0] for l in s]==[2,3,0] and pg.locator('.com').count()==0 and [l['s'][1:] for l in s]==[l['s'][1:] for l in DB['Darius']['l']],f'{m} séparé');pg.screenshot(path=f'shots/v-{m}-separe.png')
        pg.click(f'{Q} [data-i="8"]');pg.wait_for_timeout(200);s=st('Darius')['l'];chk([l['s'][0] for l in s]==[2,3,8] and [l['n'] for l in s]==[l['n'] for l in DB['Darius']['l']],f'{m} nouveau départ')
        if t:pg.click('#dl [data-f]')
        for _ in range(4):pg.click('#an');pg.wait_for_timeout(80)
        chk(st('Darius')['l']==DB['Darius']['l'],f'{m} tout annulé')
        pg.click('#vo');pg.wait_for_selector('.ar .li');pg.wait_for_timeout(500);chk(pg.locator('.ar .li').count()==2 and pg.locator('.fk').count()==1 and 'BRASIER' in pg.locator('.ar .li').nth(1).inner_text().upper(),f'{m} aperçu : 2 cartes')
        pg.screenshot(path=f'shots/v-{m}-apercu.png');k=pg.locator('.ar .li').nth(1);k.click()
        if pg.locator('.pris').count()==0:k.click()
        pg.wait_for_timeout(900);chk(pg.locator('.ar .li').count()==2 and 'DIVINE' in pg.locator('.ar .li').nth(1).inner_text().upper() and pg.locator('.fk').count()==0,f'{m} aperçu : choix de la branche');pg.screenshot(path=f'shots/v-{m}-apercu2.png');pg.click('#sb [data-f]')
        va('Ahri');chk(pg.locator('.com').count()==0,f'{m} Ahri inchangé');chk(not er,f'{m} {er}');c.close()
    b.close()
print(f'atelier : {ok}/{ok+ko}')
