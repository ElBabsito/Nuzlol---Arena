# Build (sous-tâche 6d) : données, tirage, part d'Enclume, affichage sur les 5 écrans, rangement, chevauchement
import sys,json,random
from playwright.sync_api import sync_playwright
from srv import serve,routes,SHOTS
serve()
URL='http://127.0.0.1:8765/index.html'
OK={'AP','Tank','Bruiser','Létalité','Tireur','On-hit','AD','Support','Enclume'}
fails=[];n=[0]
def chk(c,msg):
    n[0]+=1
    if not c:fails.append(msg)
def st(pg):return pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')||'{}').run")
def put(pg,run):pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",run);pg.reload();pg.wait_for_timeout(350)
def mk(team,wins=1,**kw):
    r={'start':'x','team':list(team),'dead':[],'active':team[0],'wins':wins,'losses':0,'caps':wins//3,'log':[],'reserve':[]}
    for g in range(1,wins+1):r['log'].insert(0,{'c':team[(g-1)%len(team)],'r':'V','t':'01/12 20:00','h':g})
    r.update(kw);return r
def overlap(pg):
    return pg.evaluate("""()=>[...document.querySelectorAll('.cd.hb')].map(cd=>{const t=cd.querySelector('.nt').getBoundingClientRect(),p=cd.querySelector('.bp').getBoundingClientRect(),n=cd.querySelector('.nt');
      return {name:n.textContent,over:t.right>p.left-1,cut:n.scrollWidth>n.clientWidth+1}})""")
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True);routes(ctx)
    ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.set_default_timeout(4000)
    pg.goto(URL);pg.evaluate("localStorage.removeItem('nuzlocke-arena-v2')");pg.reload()
    # 1) données : 173 champions, noms de builds valides, Enclume jamais stocké dans la liste
    D=pg.evaluate("(()=>{const s=[...document.scripts].map(x=>x.textContent).find(x=>x.includes('const BUILDS='));return JSON.parse(s.match(/const BUILDS=(\\{.*?\\});/)[1])})()")
    IDS=pg.evaluate("(()=>{const s=[...document.scripts].map(x=>x.textContent).find(x=>x.includes('const BUILDS='));return JSON.parse(s.match(/const LIST=(\\[\\[.*?\\]\\]);/)[1]).map(x=>x[0])})()")
    chk(len(D)==173 and set(D)==set(IDS),f'BUILDS couvre {len(D)} champions')
    for k,v in D.items():
        l=v.split('|');chk(l and all(x in OK-{'Enclume'} for x in l) and len(set(l))==len(l),f'builds invalides {k}: {v}')
    spot={'Ahri':['AP'],'MasterYi':['Tireur','Létalité','On-hit','Bruiser'],'MissFortune':['AD','AP','Létalité','Tireur'],'Locke':['AP'],'Ezreal':['AD','AP'],'Taric':['Tank','Bruiser','Support'],'Thresh':['Tank'],'Graves':['Tireur','Létalité','AD']}
    for k,v in spot.items():chk(sorted(D.get(k,'').split('|'))==sorted(v),f'liste {k}: {D.get(k)} au lieu de {v}')
    # 2) tirage : part d'Enclume ~20 % et tirage égal parmi les autres (vraie fonction de la page)
    for cid in ['Ahri','MasterYi','Taric','Locke']:
        res=pg.evaluate("""id=>{const s=[...document.scripts].map(x=>x.textContent).find(x=>x.includes('const BUILDS='));const B=JSON.parse(s.match(/const BUILDS=(\\{.*?\\});/)[1]);
          const pick=a=>a[Math.floor(Math.random()*a.length)];const f=new Function('BUILDS','pick','return '+s.match(/const drawBuild=(id=>\\{.*?\\});/)[1]);const d=f(B,pick);
          const c={};for(let i=0;i<100000;i++){const x=d(id);c[x]=(c[x]||0)+1}return c}""",cid)
        tot=sum(res.values());enc=res.get('Enclume',0)/tot;oth=[k for k in res if k!='Enclume']
        chk(.19<enc<.21,f'{cid}: Enclume {enc:.3f}')
        chk(set(oth)==set(D[cid].split('|')),f'{cid}: builds tirés {oth}')
        for k in oth:chk(abs(res[k]/tot-.8/len(oth))<.012,f'{cid}: {k} {res[k]/tot:.3f}')
    allres=pg.evaluate("""()=>{const s=[...document.scripts].map(x=>x.textContent).find(x=>x.includes('const BUILDS='));const B=JSON.parse(s.match(/const BUILDS=(\\{.*?\\});/)[1]);const pick=a=>a[Math.floor(Math.random()*a.length)];
      const d=new Function('BUILDS','pick','return '+s.match(/const drawBuild=(id=>\\{.*?\\});/)[1])(B,pick);const o={};for(const k in B){const z=new Set();for(let i=0;i<400;i++)z.add(d(k));o[k]=[...z]}return o}""")
    for k,v in allres.items():chk(set(v)==set(D[k].split('|'))|{'Enclume'},f'tirage incomplet {k}: {v}')
    # 3) starter : une pastille par carte, build gardé = build affiché (40 runs)
    encs=0;tot=0
    for i in range(40):
        pg.evaluate("localStorage.removeItem('nuzlocke-arena-v2')");pg.reload();pg.click('#start');pg.wait_for_selector('#pkOk')
        cards=pg.locator('.cw');ids=[cards.nth(k).get_attribute('data-c') for k in range(3)];pills=[cards.nth(k).locator('.bp').inner_text() for k in range(3)]
        for c,pl in zip(ids,pills):
            tot+=1;encs+=pl.upper()=='ENCLUME'
            chk(any(pl.upper()==x.upper() for x in D[c].split('|')+['Enclume']),f'starter {c}: pastille {pl}')
        k=i%3;cards.nth(k).click();pg.click('#pkOk');pg.wait_for_timeout(450)
        ids2=[cards.nth(j).get_attribute('data-c') for j in range(3)];pills2=[cards.nth(j).locator('.bp').inner_text() for j in range(3)]
        for c,pl in zip(ids2,pills2):
            tot+=1;encs+=pl.upper()=='ENCLUME'
            chk(any(pl.upper()==x.upper() for x in D[c].split('|')+['Enclume']),f'2e starter {c}: pastille {pl}')
        k2=(i//3)%3;cards.nth(k2).click();pg.click('#pkOk');pg.wait_for_timeout(450)
        rp=[x.upper() for x in pg.locator('#ovBody .bp').all_inner_texts()]
        chk(rp==[pills[k].upper(),pills2[k2].upper()],f'récap : pastilles {rp} vs {pills[k]},{pills2[k2]}')
        pg.click('#duoGo');pg.wait_for_timeout(150)
        r=st(pg);chk(set(r['build'])=={ids[k],ids2[k2]} and r['build'][ids[k]].upper()==pills[k].upper() and r['build'][ids2[k2]].upper()==pills2[k2].upper(),f'starters gardés {r.get("build")} vs {pills[k]},{pills2[k2]}')
        chk(pg.is_hidden('#ov') and r['team']==[ids[k],ids2[k2]],f'starters non validés {pg.locator(".cw").count()} {ids[k]} {r["team"]}')
    chk(.08<encs/tot<.35,f'part Enclume à la sélection {encs}/{tot}')
    pg.screenshot(path=SHOTS+'/b_home.png')
    # starter : fond qui ferme sans valider -> pas de run, nouveau tirage
    pg.evaluate("localStorage.removeItem('nuzlocke-arena-v2')");pg.reload();pg.click('#start');pg.wait_for_selector('#pkOk');pg.mouse.click(5,5);pg.wait_for_timeout(150)
    chk(not st(pg),'starter annulé a créé un run')
    pg.click('#start');pg.wait_for_selector('#pkOk');pg.click('.cw >> nth=0');pg.click('#pkOk');pg.wait_for_timeout(450);pg.mouse.click(5,5);pg.wait_for_timeout(150)
    chk(not st(pg),'2e starter annulé a créé un run')
    # 4) capture : pastilles = r.offerB, rechargement garde les builds, relance retire, capture garde le build
    put(pg,mk(['Ahri','Darius'],wins=3,caps=0,rerolls=2))
    if pg.is_hidden('#ov'):pg.click('#cur')
    pg.wait_for_selector('#cpOk');r=st(pg)
    def pills():return {pg.locator('.cw').nth(k).get_attribute('data-c'):pg.locator('.cw').nth(k).locator('.bp').inner_text().upper() for k in range(pg.locator('.cw').count())}
    P=pills();chk(set(P)==set(r['offer']) and all(P[c]==r['offerB'][c].upper() for c in P),f'capture pastilles {P} vs {r.get("offerB")}')
    pg.reload();pg.wait_for_timeout(350)
    if pg.is_hidden('#ov'):pg.click('#cur')
    pg.wait_for_selector('#cpOk');chk(pills()==P,'builds changés au rechargement')
    pg.click('#cpRe');pg.wait_for_timeout(150);r2=st(pg);P2=pills()
    chk(r2['rerolls']==1 and set(P2)==set(r2['offer']) and all(P2[c]==r2['offerB'][c].upper() for c in P2),'relance : builds incohérents')
    chk(set(r2['offerB'])==set(r2['offer']),'relance : offerB pas renouvelé')
    c=pg.locator('.cw').nth(2).get_attribute('data-c');pg.locator('.cw').nth(2).click();pg.click('#cpOk');pg.wait_for_timeout(150)
    r3=st(pg);chk(r3['build'].get(c,'').upper()==P2[c] and 'offerB' not in r3 and 'offer' not in r3,f'capture : build gardé {r3.get("build")}')
    pg.click('button:has-text("Continuer")');pg.wait_for_timeout(200)
    # ancienne sauvegarde avec offer sans offerB
    put(pg,mk(['Ahri'],wins=3,caps=0,offer=['Zed','Lux','Jinx']))
    if pg.is_hidden('#ov'):pg.click('#cur')
    pg.wait_for_selector('#cpOk');r=st(pg);P=pills()
    chk(r['offer']==['Zed','Lux','Jinx'] and set(r.get('offerB',{}))=={'Zed','Lux','Jinx'} and all(P[c]==r['offerB'][c].upper() for c in P),'offer sans offerB non complété')
    # capture avec cordée pleine -> camp, build gardé
    put(pg,mk(['Ahri','Darius','Jinx','Leona','Zed'],wins=6,caps=1,build={'Ahri':'AP'}))
    if pg.is_hidden('#ov'):pg.click('#cur')
    pg.wait_for_selector('#cpOk');P=pills();c=pg.locator('.cw').nth(0).get_attribute('data-c');pg.locator('.cw').nth(0).click();pg.click('#cpOk');pg.wait_for_timeout(150)
    r=st(pg);chk(c in r['reserve'] and r['build'][c].upper()==P[c],'capture vers le camp : build perdu')
    # 5) Équipe : pastilles = builds, ancien run sans builds -> tirés une fois puis gardés
    put(pg,mk(['Ahri','MasterYi','Nunu','Thresh','KSante'],wins=4,caps=1,nick={'Thresh':'Le Gardien'}))
    chk(not st(pg).get('build'),'préparation')
    pg.click('.fb[data-p=team]');pg.wait_for_timeout(200);r=st(pg)
    chk(set(r.get('build',{}))=={'Ahri','MasterYi','Nunu','Thresh','KSante'},f'ancien run : builds non tirés {r.get("build")}')
    for k in range(5):
        cw=pg.locator('.tlist .cw').nth(k);c=cw.get_attribute('data-c')
        chk(cw.locator('.bp').inner_text().upper()==r['build'][c].upper(),f'Équipe {c}')
        chk(r['build'][c] in set(D[c].split('|'))|{'Enclume'},f'build hors liste {c}')
    chk(pg.locator('.tlist .cw').nth(3).locator('.cd i').count()==0 and pg.locator('.tlist .cw').nth(3).locator('.nt').inner_text()=='Le Gardien','surnom + build : le surnom remplace le nom')
    B0=r['build'];pg.reload();pg.wait_for_timeout(300);pg.click('.fb[data-p=team]');chk(st(pg)['build']==B0,'builds retirés au rechargement')
    pg.screenshot(path=SHOTS+'/b_equipe.png')
    # 6) fiche : ligne Build = pastille, non cliquable, pas de « bientôt »
    pg.locator('.tlist .cw').nth(1).click();pg.wait_for_selector('#fBuild')
    chk(pg.inner_text('#fBuild').upper()==B0['MasterYi'].upper(),'fiche : build')
    pg.locator('.frow[data-k=build]').click();pg.wait_for_timeout(200)
    chk('bientôt' not in pg.inner_text('#ovBody').lower(),'fiche : « bientôt » encore là')
    pg.screenshot(path=SHOTS+'/b_fiche.png')
    pg.click('.frow[data-k=skin]');chk(pg.inner_text('.ftoast')=='Le skin change en évoluant' and pg.inner_text('#fBuild').upper()==B0['MasterYi'].upper(),'fiche après skins')
    pg.click('#fClose')
    # 7) choix du champion joué : pastille sous chaque médaillon ; solo
    pg.click('#cur');pg.wait_for_selector('#gW')
    for k in range(pg.locator('.pick .pk').count()):
        e=pg.locator('.pick .pk').nth(k);chk(e.locator('.bp').inner_text().upper()==B0[e.get_attribute('data-c')].upper(),'choix : pastille')
    pg.screenshot(path=SHOTS+'/b_choix.png')
    pg.locator('.pick .pk').nth(2).click();pg.click('#gW');pg.wait_for_timeout(500)
    chk(st(pg)['build']==B0,'build changé après une victoire')
    put(pg,mk(['MissFortune'],wins=1,build={'MissFortune':'Létalité'}));pg.click('#cur');pg.wait_for_selector('#gW')
    chk(pg.locator('.cname + .bp').inner_text().upper()=='LÉTALITÉ','solo : pastille')
    # 8) camp : pastilles cordée + réserve, échange garde les builds
    put(pg,mk(['Ahri','Garen','Jinx','Leona','Zed'],wins=10,caps=3,reserve=['Nunu','MissFortune'],build={'Ahri':'AP','Nunu':'Tank'}))
    pg.wait_for_timeout(1200)  # le camp s'ouvre tout seul : lui laisser le temps
    if pg.locator('.camp').count()==0 and pg.is_hidden('#ov'):pg.click('#cur')
    pg.wait_for_selector('.camp');r=st(pg)
    chk(len(r['build'])==7,f'camp : builds tirés {r["build"]}')
    for k in range(pg.locator('.cm[data-z=t], .cm[data-z=r]').count()):
        e=pg.locator('.cm[data-z=t], .cm[data-z=r]').nth(k);c=e.get_attribute('aria-label').split(',')[0]
    cms=pg.evaluate("[...document.querySelectorAll('.cm[data-z=t],.cm[data-z=r]')].map(b=>[b.querySelector('span').textContent,(b.querySelector('.bp')||{}).textContent])")
    NM={'Ahri':'Ahri','Garen':'Garen','Jinx':'Jinx','Leona':'Leona','Zed':'Zed','Nunu':'Nunu et Willump','MissFortune':'Miss Fortune'}
    for c,nmv in NM.items():chk([nmv,r['build'][c]] in cms,f'camp : {c}')
    pg.screenshot(path=SHOTS+'/b_camp.png')
    pg.locator('.cm[data-z=r]').nth(0).click();pg.locator('.cm[data-z=t]').nth(1).click();pg.wait_for_timeout(200)
    chk(st(pg)['build']==r['build'],'camp : builds changés par un échange')
    pg.click('#campGo')
    # 9) texte injecté dans le build affiché tel quel
    put(pg,mk(['Ahri'],wins=1,build={'Ahri':'<img src=x onerror=alert(1)>'}))
    pg.click('.fb[data-p=team]');chk(pg.locator('.tlist .bp').inner_text()=='<img src=x onerror=alert(1)>' and pg.locator('.tlist .bp img').count()==0,'build injecté interprété')
    if errs:fails.append('erreurs JS '+str(errs[:3]))
    ctx.close()
    # 10) chevauchement nom / pastille : 173 champions + surnoms de 16 caractères, 2 tailles
    for vp in [(390,844),(360,640)]:
        ctx=b.new_context(viewport={'width':vp[0],'height':vp[1]});routes(ctx);pg=ctx.new_page();pg.goto(URL)
        cuts=0
        for i in range(0,173,5):
            team=IDS[i:i+5];put(pg,mk(team,wins=1,build={c:('Enclume' if k%2 else 'Létalité') for k,c in enumerate(team)}))
            pg.click('.fb[data-p=team]');pg.wait_for_timeout(120)
            for o in overlap(pg):
                chk(not o['over'],f'{vp[0]} chevauchement {o["name"]}');cuts+=o['cut']
            pg.click('.thead .close')
        chk(cuts==0,f'{vp[0]} : {cuts} noms de champion coupés')
        put(pg,mk(['Ahri','Zed'],wins=1,nick={'Ahri':'WWWWWWWWWWWWWWWW','Zed':'Mon petit Zed !!'},build={'Ahri':'Enclume','Zed':'Létalité'}))
        pg.click('.fb[data-p=team]');pg.wait_for_timeout(150)
        for o in overlap(pg):chk(not o['over'],f'{vp[0]} chevauchement surnom {o["name"]}')
        pg.screenshot(path=SHOTS+f'/b_surnoms_{vp[0]}.png')
        ctx.close()
    b.close()
print(f'{n[0]} vérifications');print('ÉCHECS',fails[:15]) if fails else print('AUCUN ÉCHEC');sys.exit(1 if fails else 0)
