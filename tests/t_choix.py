# 2e choix d'une lignée (25/12) : à un palier, le joueur choisit entre deux skins ; gardé ensuite, jamais redemandé
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_evolutions.py'),encoding='utf-8').read().split('with sync_playwright')[0])
B='Blitzcrank';F=lambda s,b:{B:{'s':s,'e':['ombre' if x>0 else None for x in s],'n':'Lignée du lancier','b':b}}
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for W,H in ((1440,900),(393,851)):
        T=f'{W} ';c,p,er=new(b,W,H)
        put(p,mk({B:4,'Garen':1},lin=F([1,20,-1],[1,21,'lumiere']),evp={B:3},skin={B:1}));note(p,B);v=suite(p,1);r=st(p)
        chk([x[0] for x in v]==['arbre','anim'] and v[0][1]==2,T+f'deux choix puis animation {v}');chk('Renégat' in v[0][2][0] and 'Parangon' in v[0][2][1] and 'Lignée' not in v[0][2][0],T+'noms des skins')
        chk(r['skin'][B]==21 and r['lin'][B]['s']==[1,21,-1] and r['lin'][B]['e'][1]=='lumiere' and 'b' not in r['lin'][B],T+'2e choix gardé dans la lignée')
        note(p,B);suite(p);note(p,B);v=suite(p);chk(not [x for x in v if x[0]=='arbre'] and st(p)['skin'][B]==21,T+f'pas redemandé à 7 {v}')
        put(p,mk({B:4,'Garen':1},lin=F([1,20,-1],[1,21,'lumiere']),evp={B:3},skin={B:1}));note(p,B);v=suite(p,0);chk(st(p)['skin'][B]==20,T+'1er choix')
        put(p,mk({B:6,'Garen':1},lin=F([1,4,20],[2,21,'lumiere']),evp={B:5},skin={B:4}));note(p,B);v=suite(p,1);chk(v[1][1]=='leg' and st(p)['skin'][B]==21,T+f'Légende au choix {v}')
        put(p,mk({B:4,'Garen':1},lin=F([1,20,-1],[1,21,'lumiere']),evp={B:3},skin={B:1},fau={B:'b'}));note(p,B);v=suite(p,1);chk(len(v)==2 and v[1][1]=='ins' and st(p)['ux'][B]['21'][0]=='b',T+f'instable après le choix {v}')
        put(p,mk({B:2,'Garen':1},lin=F([20,29,-1],[0,21,'lumiere']),evp={}));note(p,B);p.wait_for_selector('.li');p.reload();p.wait_for_timeout(700);v=suite(p,1);chk(v and v[0][0]=='arbre' and st(p)['skin'][B]==21,T+f'page rechargée pendant le choix {v}')
        chk(not er,T+f'erreurs {er[:2]}');c.close()
    for W,H in ((1280,720),(1920,1080),(2560,1440)):
        c,p,er=new(b,W,H,rm=False,fast=1);put(p,mk({B:4,'Garen':1},lin=F([1,20,-1],[1,21,'lumiere']),evp={B:3},skin={B:1}));note(p,B);p.wait_for_selector('.li');p.wait_for_timeout(900);p.hover('.li >> nth=1');p.wait_for_timeout(1500)
        z=p.evaluate("()=>[...document.querySelectorAll('.li,.ear h2,.ra')].every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight})");chk(z,f'{W} tout dans l’écran');p.screenshot(path=f'{srv.SHOTS}/choix_{W}.png');chk(not er,f'{W} {er[:2]}');c.close()
    b.close()
print(f'{ok} OK, {fail} échec(s)');raise SystemExit(fail>0)
