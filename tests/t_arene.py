# Arène en deux temps : choix, entrée, escalier du classement, reprise après fermeture, Journal, 4 tailles d'écran (NZFONTS, NZSHOTS)
import sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.argv=[R+'/tools/film/essai.py'];os.environ['NZROOT']=R
import socketserver;socketserver.BaseServer.handle_error=lambda *a:None
exec(open(sys.argv[0]).read())
O=OUT+'/arene-';ok=lambda n,x:print('OK ' if x else 'ECHEC',n)
def boot(c,r):
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');r.pop('ev',None)
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200);return pg
get=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
def enter(pg,c='Jinx'):
    pg.click('#cur');pg.wait_for_selector('.arn.p1');pg.click(f'.arc[data-c={c}]');pg.click('#gE');pg.wait_for_selector('.arn.p2',timeout=20000);pg.wait_for_timeout(900)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    mk=lambda w=1600,h=900,**k:(lambda c:(srv.routes(c,ev=False),c)[1])(b.new_context(viewport=dict(width=w,height=h),service_workers='block',**k))
    c=mk();pg=boot(c,run(8,bon={}));enter(pg);pg.click('[data-p="5"]');ok('accord au féminin','jouée' in pg.text_content('#gI'));pg.close();pg=boot(c,run(8,bon={'bouclier':1}));enter(pg);ok('ar gardé',get(pg)['ar']=={'g':8,'c':'Jinx'})
    pg.reload();pg.wait_for_timeout(1200);pg.click('#cur');pg.wait_for_selector('.arn');ok('retour direct à l escalier','p2' in pg.get_attribute('#ovBody','class'))
    ok('titre sur deux lignes',pg.text_content('.rcT h2')=='Jinx' and pg.text_content('.rcT .tp')=="est dans l'arène" and pg.is_visible('.rcT .tp'));ok('valider bloqué',pg.is_disabled('#gV'))
    pg.click('.arx');pg.wait_for_timeout(300);pg.click('#cur');pg.wait_for_selector('.arn.p2');pg.click('#gC');pg.wait_for_timeout(500);ok('changer','ar' not in get(pg) and pg.is_visible('.arc[data-c=Garen]'))
    pg.click('.arc[data-c=Garen]');pg.click('#gE');pg.wait_for_selector('.arn.p2',timeout=20000);pg.wait_for_timeout(900);pg.click('[data-p="4"]');ok('bouclier annoncé','Bouclier' in pg.text_content('#gI'))
    pg.click('[data-p="3"]');ok('texte effacé',pg.text_content('#gI')=='');pg.click('#gV');pg.wait_for_timeout(5200);r=get(pg);ok('3e = victoire',r['log'][0]['r']=='V' and r['log'][0]['pl']==3 and 'ar' not in r and not r['log'][0].get('top'));pg.close()
    for n,t in ((1,'t'),(2,'v'),(4,'d'),(6,'d')):
        c2=mk(reduced_motion='reduce');pg=boot(c2,run(8,bon={}));enter(pg);pg.click(f'[data-p="{n}"]');pg.click('#gV');pg.wait_for_timeout(700);r=get(pg);l=r['log'][0];ok(f'place {n}',l['pl']==n and l['r']==('V' if n<4 else 'D') and bool(l.get('top'))==(n==1) and (('Jinx' in r['team'])==(n<4)))
        if n==6:
            pg.reload();pg.wait_for_timeout(900);pg.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(x=>/journal/i.test(x.getAttribute('aria-label')||x.textContent));b&&b.click()}");pg.wait_for_timeout(700);ok('journal « 6e place »','6e place' in pg.inner_text('body'));pg.screenshot(path=O+'journal.png')
        c2.close()
    for w,h,k in ((1280,720,{}),(1920,1080,{}),(2560,1080,{}),(1280,577,{})):
        c3=mk(w,h);pg=boot(c3,run(8,bon={}));enter(pg);pg.click('[data-p="1"]');pg.wait_for_timeout(600);z=pg.evaluate("()=>{const f=s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};return [f('.sth'),f('.rcT .tp'),f('#gV'),f('.ares')]}");ok(f'{w}x{h} tient',z[0][1]>=z[1][3]-4 and z[2][3]<=h and z[3][3]<=z[2][1] and z[3][0]>=0);pg.click('[data-p="5"]');pg.wait_for_timeout(500);pg.screenshot(path=f'{O}{w}.png');c3.close()
    b.close()
