import time,srv
import os
import random,sys,json
from playwright.sync_api import sync_playwright
from srv import serve,routes,SHOTS,ROOT
serve()
URL='http://127.0.0.1:8765/index.html'
fails=[];stats={'runs':0,'games':0,'camps':0,'fiches':0,'nicks':0,'journal':0,'summit':0,'reload':0,'swaps':0}
def st(pg):return pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')||'{}').run")
def bon(pg,k):
    r=st(pg) or {}
    return (r.get('rerolls') or 0) if k=='relance' else ((r.get('obj') or {}).get(k) or (r.get('bon') or {}).get(k) or 0)
def run_one(pg,seed,vp):
    rnd=random.Random(seed);steps=0
    if fails: print(fails); raise SystemExit(1)
    pg.click('#start');pg.wait_for_timeout(120)
    while steps<400:
        steps+=1
        ov=not pg.is_hidden('#ov')
        if ov:
            if INV and pg.evaluate("document.getElementById('ovBody').classList.contains('ivon')"):  # invocation : passée d'un toucher ou attendue
                stats['invocations']=stats.get('invocations',0)+1
                if rnd.random()<.6:pg.mouse.click(5,5)
                else:pg.wait_for_timeout(1500)
                pg.wait_for_timeout(700);continue
            if pg.locator('.escr').count():  # évolution (22/12) : arbre des lignées ou animation
                pg.wait_for_selector('.li,.ecv[role=img]',timeout=20000)
                for tour in range(3):  # un 2e arbre peut suivre : deux skins au même palier
                    if not pg.locator('.li').count():break
                    k=pg.locator('.li').nth(rnd.randrange(pg.locator('.li').count()));k.click()
                    pg.wait_for_timeout(120)
                    if pg.locator('.ear:not(.pris)').count() and k.count():k.click()
                    stats['arbres']=stats.get('arbres',0)+1
                    if tour:stats['2e choix']=stats.get('2e choix',0)+1
                    try:pg.wait_for_selector('.ear:not(.pris) .li,.ecv[role=img]',timeout=20000)
                    except Exception:pg.screenshot(path=os.environ.get('NZSHOTS','.')+'/runs-arbre.png');raise
                pg.wait_for_selector('#evGo',timeout=60000);stats['evo '+pg.evaluate("document.querySelector('.efin').className.split(' ')[1]")]=stats.get('evo '+pg.evaluate("document.querySelector('.efin').className.split(' ')[1]"),0)+1
                pg.click('#evGo');pg.wait_for_timeout(450);continue
            if pg.locator('#shOk').count():stats['shiny']=stats.get('shiny',0)+1;pg.locator('.brw').nth(rnd.randrange(pg.locator('.brw').count())).click();pg.click('#shOk');pg.wait_for_timeout(300);continue
            if pg.locator('#shSk').count():stats['skin_shiny']=stats.get('skin_shiny',0)+1;pg.locator('.sgrid .st').nth(rnd.randrange(pg.locator('.sgrid .st').count())).click();pg.click('#shSk');pg.wait_for_timeout(300);continue
            if pg.locator('#ovBody .fc.dn').count():  # PC (21/12) : cartes à retourner, au clic une par une ou d'un coup
                stats['retournees']=stats.get('retournees',0)+1
                for q in range(6):
                    if not pg.locator('#ovBody .fc.dn').count():break
                    if rnd.random()<.5:pg.keyboard.press('Space')
                    elif pg.locator('.big.all:not([disabled])').count():pg.locator('.big.all').click()
                    pg.wait_for_timeout(700)
                pg.wait_for_function("!document.querySelector('.big.all')",timeout=9000);continue
            if pg.locator('#pkOk').count():pg.locator('.cw').nth(rnd.randrange(pg.locator('.cw').count())).click();pg.click('#pkOk');pg.wait_for_timeout(350);continue
            if pg.locator('#duoGo').count():stats['departs_duo']=stats.get('departs_duo',0)+1;pg.click('#duoGo');pg.wait_for_timeout(100);continue
            if pg.locator('#cpOk').count():
                if pg.locator('#cpRe').count() and rnd.random()<.3:pg.click('#cpRe');continue
                pg.locator('.cw').nth(0).click();pg.click('#cpOk');continue
            if pg.locator('.camp,.cscr').count():
                stats['camps']+=1
                r=st(pg)
                for _ in range(rnd.randrange(3)):
                    R=pg.locator('.cm[data-z=r], .cpc[data-z=r]:not(.off) .pnw');T=pg.locator('.cm[data-z=t], .cm[data-z=e], .cpc[data-z=t] .pnw, .cpe')
                    if R.count() and T.count():
                        R.nth(rnd.randrange(R.count())).click();T.nth(rnd.randrange(T.count())).click();stats['swaps']+=1;pg.wait_for_timeout(500 if pg.locator('.cscr').count() else 0)
                tm=st(pg)['team'];
                if len(tm)>5 or len(set(tm))!=len(tm):fails.append(f'équipe invalide au camp {tm}')
                if rnd.random()<.2:pg.reload();stats['reload']+=1;pg.wait_for_timeout(500);continue
                pg.click('#campGo');pg.wait_for_timeout(100);continue
            # événements : pacte, défi, voyageur, résultats, pastilles
            if pg.locator('.pof,.rco').count():
                if rnd.random()<.2:pg.click('#pNo');stats['pactes_refuses']=stats.get('pactes_refuses',0)+1;pg.wait_for_timeout(400);continue
                k=rnd.randrange(pg.locator('.pof,.rco').count());kk=pg.locator('.pof,.rco').nth(k).get_attribute('data-k');pp=pg.locator('.pof,.rco').nth(k).get_attribute('data-p');b0=bon(pg,kk)
                if (kk,pp) in (('relance','dette'),('choix','maigre')):fails.append(f'pacte incohérent {kk} {pp}')
                pg.locator('.pof,.rco').nth(k).click();pg.click('#pOk');pg.wait_for_selector('.rcP',state='detached',timeout=9000);pg.wait_for_timeout(450);stats['pactes']=stats.get('pactes',0)+1;stats['prix '+pp]=stats.get('prix '+pp,0)+1
                if bon(pg,kk)!=b0+1:fails.append(f'pacte {kk} non ajouté')
                continue
            if pg.locator('.dfo,.dfp').count():
                if rnd.random()<.25:pg.click('#dNo');stats['defis_refuses']=stats.get('defis_refuses',0)+1
                else:pg.locator('.dfo,.dfp').nth(rnd.randrange(pg.locator('.dfo,.dfp').count())).click();pg.click('#dOk');stats['defis']=stats.get('defis',0)+1;pg.wait_for_function("()=>!document.querySelector('.rcD.go')||document.getElementById('ov').hidden")
                pg.wait_for_timeout(450);continue
            if pg.locator('.rcM').count():  # mentor sur PC (24/12) : élève puis leçon
                t0=st(pg);P=lambda r,c:(r.get('pb') or {}).get(c,0);L=pg.locator('[data-t]:not([disabled])');c=L.nth(rnd.randrange(L.count())).get_attribute('data-t');pg.click(f'[data-t="{c}"]');pg.wait_for_timeout(700)
                i=1 if pg.is_enabled('.p1') and rnd.random()<.6 else 0
                if pg.is_enabled('.p1') and not (t0.get('fau') or {}).get(c):fails.append(f'corriger sans faute {c}')
                pg.click(f'.p{i}');pg.click('#mGo');r1=st(pg);stats[f'mentor {i}']=stats.get(f'mentor {i}',0)+1
                if r1['ev'].get('m')!={'c':c,'l':i} or P(r1,c)!=P(t0,c)+(i==0) or (i and (r1.get('fau') or {}).get(c)) or any(P(r1,x)!=P(t0,x) for x in t0['team'] if x!=c):fails.append(f'mentor {c} {i}')
                pg.wait_for_selector('.rcM',state='detached',timeout=15000);pg.wait_for_timeout(300);continue
            if pg.locator('.rcY').count():  # voyageur sur PC (24/12) : la balance
                t0=st(pg);e0=t0['ev'];stats['voy_ecrans']=stats.get('voy_ecrans',0)+1
                if len(e0['vo'])!=3 or any(v['k'] not in range(5) for v in e0['vr'].values()):fails.append(f'offres {e0}')
                if rnd.random()<.2:
                    pg.click('#vNo');stats['voy_refus']=stats.get('voy_refus',0)+1;pg.wait_for_selector('.rcY',state='detached',timeout=9000);pg.wait_for_timeout(300)
                    if st(pg)['team']!=t0['team']:fails.append('refus : cordée changée')
                    continue
                L=[(o,c) for o in e0['vo'] for c in t0['team']];rnd.shuffle(L);fait=False
                for o,c in L:
                    pg.click(f'[data-o="{o}"]')
                    if pg.get_attribute(f'[data-t="{c}"]','aria-pressed')!='true':pg.click(f'[data-t="{c}"]')
                    for _ in range(4):
                        if pg.is_enabled('#vGo') or not pg.locator('.voX:not([disabled])').count() or rnd.random()<.3:break
                        pg.locator('.voX:not([disabled])').first.click()
                    if pg.is_enabled('#vGo'):
                        nb={b.get_attribute('data-z'):int(b.locator('em').inner_text() if b.locator('em').count() else 1) for b in pg.locator('.voZ').all()}
                        pg.click('#vGo');r1=st(pg);v=e0['vr'][o];fait=True
                        w=sum(1 for l in r1['log'] if l['c']==o and l['r']=='V')+(r1.get('pb') or {}).get(o,0)
                        if o not in r1['team'] or c in r1['team'] or len(r1['team'])!=len(t0['team']) or w!=[0,2,3,5,7][v['k']] or (r1.get('skin') or {}).get(o,0)!=v['s'] or bool((r1.get('shiny') or {}).get(o))!=bool(v.get('sh')):fails.append(f'échange {c} {o} {v}')
                        for k,n in nb.items():
                            if ((r1.get('rerolls') or 0) if k=='relance' else (r1.get('bon') or {}).get(k) or 0)!=((t0.get('rerolls') or 0) if k=='relance' else t0['bon'].get(k) or 0)-n:fails.append(f'bonus {k} mal dépensé')
                            stats['voy_bonus']=stats.get('voy_bonus',0)+n
                        if v.get('sh') and not (t0.get('shiny') or {}).get(c):fails.append('shiny contre normal')
                        stats['voyageurs']=stats.get('voyageurs',0)+1;stats[f"voy_rang{v['k']}"]=stats.get(f"voy_rang{v['k']}",0)+1;break
                if not fait:fails.append(f'aucune offre à portée {e0}');pg.click('#vNo')
                pg.wait_for_selector('.rcY',state='detached',timeout=15000);pg.wait_for_timeout(300);continue
            if pg.locator('#vOk').count():
                if rnd.random()<.3:pg.click('#vNo');stats['voy_refus']=stats.get('voy_refus',0)+1
                else:pg.locator('.cw').nth(rnd.randrange(pg.locator('.cw').count())).click();pg.click('#vOk')
                pg.wait_for_timeout(450);continue
            if pg.locator('#vGo').count():
                n_=pg.locator('.vteam .pk').count();pg.locator('.vteam .pk').nth(rnd.randrange(n_)).click();t0=st(pg)['team'][:]
                pg.click('#vGo');pg.wait_for_timeout(450);t1=st(pg)['team']
                if len(t1)!=len(t0) or len(set(t1)&set(t0))!=len(t0)-1:fails.append(f'échange voyageur {t0} {t1}')
                stats['voyageurs']=stats.get('voyageurs',0)+1;continue
            if pg.locator('#erOk').count():
                tx=pg.inner_text('#ovBody');stats['res '+('brouillard' if 'brouillard' in tx else 'défi ok' if 'réussi' in tx else 'défi raté')]=stats.get('res '+('brouillard' if 'brouillard' in tx else 'défi ok' if 'réussi' in tx else 'défi raté'),0)+1
                pg.click('#erOk');pg.wait_for_timeout(400);continue
            if pg.locator('#stOk').count():
                pg.locator('.brw,.asW').nth(rnd.randrange(9)).click();pg.click('#stOk');pg.wait_for_timeout(400);stats['strateges']=stats.get('strateges',0)+1
                if not (st(pg).get('gb') or {}).get('b'):fails.append('stratège sans build')
                continue
            if pg.locator('.filx').count():  # filets (02/01/2027) : choisir les vaincus, lancer, ou refermer sans rien perdre
                r0=st(pg);kf='filet2' if pg.locator('.filx.or').count() else 'filet1';n0=(r0.get('obj') or {}).get(kf,0)
                if rnd.random()<.15:
                    pg.click('#zkQ');pg.wait_for_function("!document.querySelector('.filx')",timeout=9000)
                    if (st(pg).get('obj') or {}).get(kf,0)!=n0:fails.append('filet perdu en fermant')
                    continue
                N=1 if kf=='filet2' else 3
                for _ in range(N):
                    c=rnd.choice(pg.eval_on_selector_all('.ntc:not(:disabled)[aria-pressed=false]','e=>e.map(x=>x.dataset.c)'));pg.evaluate("c=>document.querySelector('.ntc[data-c='+JSON.stringify(c)+']').click()",c);pg.wait_for_timeout(120)
                pg.click('#ntU');r1=st(pg);stats[kf]=stats.get(kf,0)+1;c=r1['log'][0]
                if (r1.get('obj') or {}).get(kf,0)!=n0-1 or c['r']!='C' or len(r1['team'])!=min(5,len(r0['team'])+1) or r1['caps']!=r0['caps']:fails.append('filet mal enregistré')
                pg.wait_for_selector('.ntR.in',timeout=25000);pg.wait_for_timeout(200);pg.click('#ntK');pg.wait_for_function("!document.querySelector('.filx')",timeout=9000);pg.wait_for_timeout(300);continue
            if pg.locator('.zk').count():  # sac (01/01/2027) : un ou deux objets au clic ou en glissant, puis croix
                if rnd.random()<.75:
                    L=pg.eval_on_selector_all('.zkF:first-child .zkI','e=>e.map(x=>x.dataset.k)')
                    if L:
                        k=rnd.choice(L);r0=st(pg);n0=bon(pg,k);[x.click() for x in pg.locator('.zkI.on').all()[:1]];pg.mouse.move(3,895);pg.wait_for_timeout(300);pg.click(f'.zkI[data-k={k}]');pg.wait_for_timeout(200)
                        if pg.locator('.zkI.on').count()==0:pg.click(f'.zkI[data-k={k}]');pg.wait_for_timeout(200)
                        C=pg.locator('.zkH.oui .pnw')
                        if C.count():C.nth(rnd.randrange(C.count())).click();pg.wait_for_timeout(330)
                        b=pg.locator('#zkU:not([disabled])')
                        if b.count():
                            if k in('filet1','filet2'):b.click();pg.wait_for_selector('.filx',timeout=9000);pg.wait_for_timeout(500);continue
                            b.click();r1=st(pg);stats['objet '+k]=stats.get('objet '+k,0)+1
                            if ((r1.get('obj') or {}).get(k) or 0)!=n0-1:fails.append(f'objet {k} pas retiré')
                            if k=='tente':pg.wait_for_selector('.cscr',timeout=9000);pg.wait_for_timeout(400);continue
                            if k=='boussole':pg.wait_for_function("document.getElementById('ov').hidden",timeout=9000);continue
                            pg.wait_for_timeout(2600)
                            if pg.locator('.escr').count():stats['evo par objet']=stats.get('evo par objet',0)+1;continue
                            if rnd.random()<.5:continue
                pg.click('#zkQ');pg.wait_for_timeout(450);continue
            if pg.locator('.mk').count():  # marchand
                stats['marchands']=stats.get('marchands',0)+1
                for _ in range(rnd.randrange(3)):
                    O=pg.locator('.mkO:not([disabled])')
                    if not O.count():break
                    O.nth(rnd.randrange(O.count())).click();pg.wait_for_timeout(150)
                    if pg.is_enabled('#mkA'):
                        r0=st(pg);pg.click('#mkA');r1=st(pg);stats['achats']=stats.get('achats',0)+1
                        if not 0<=r1['or']<r0['or'] or sum(r1['obj'].values())!=sum(r0['obj'].values())+1:fails.append('achat')
                        pg.wait_for_timeout(2400)
                if rnd.random()<.15:pg.reload();stats['reload']+=1;pg.wait_for_timeout(700);continue
                pg.click('#mkP');pg.wait_for_selector('.mk',state='hidden',timeout=15000);pg.wait_for_timeout(400);continue
            t=pg.inner_text('#ovBody')
            if 'a quitté la cordée' in t:
                stats['departs']=stats.get('departs',0)+1;rr=st(pg)
                if not rr.get('gone'):fails.append('message de départ sans départ en attente')
                if pg.locator('.letter,.plq .lt').count()!=1:fails.append('billet absent')
                pg.click('button:has-text("Compris")');pg.wait_for_timeout(300);continue
            if 'Nouveau run' in t:
                if 'Sommet' in t:stats['summit']+=1
                rr=st(pg);bm=rr.get('build') or {};allc=[l['c'] for l in rr['log'] if l['r']=='C']+[rr['log'][-1]['c']]
                miss=[c for c in allc if c not in bm]
                if miss:fails.append(f'champions sans build {miss}')
                stats['enclume']=stats.get('enclume',0)+sum(1 for v in bm.values() if v=='Enclume');stats['bt']=stats.get('bt',0)+len(bm)
                PN=pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-pantheon')||'null')")
                if not PN or not PN['runs'] or PN['runs'][0]['n']!=rr.get('n') or PN['runs'][0]['st']!=('sum' if 'Sommet' in t else 'fall') or PN['runs'][0]['r']['wins']+PN['runs'][0]['r']['losses']!=rr['wins']+rr['losses']:fails.append(f"Panthéon : run n°{rr.get('n')} mal gardée")
                else:stats['pantheon']=stats.get('pantheon',0)+1
                stats['games']+=st(pg)['wins']+st(pg)['losses'];pg.click('text=Nouveau run');return
            for lbl in ['Oui, défaite','Continuer']:
                if lbl=='Oui, défaite' and pg.locator(f'button:has-text("{lbl}")').count():
                    rr=st(pg);sh_=bon(pg,'bouclier')>0;nd0=len(rr['dead']);pg.locator(f'button:has-text("{lbl}")').click();pg.wait_for_timeout(450);r3=st(pg)
                    if sh_ and (len(r3['dead'])!=nd0 or not r3['log'][0].get('sh') if r3['log'][0]['r']=='D' else False):fails.append('bouclier ignoré')
                    if sh_:stats['boucliers']=stats.get('boucliers',0)+1
                    if not sh_ and len(r3['dead'])!=nd0+1:fails.append('défaite sans cimetière')
                    if not sh_ and r3['dead'] and r3['dead'][0]['c'] in r3['team']:fails.append('mort encore dans l\'équipe')
                    break
                if pg.locator(f'button:has-text("{lbl}")').count():pg.locator(f'button:has-text("{lbl}")').click();pg.wait_for_timeout(450);break
            else:
                if pg.locator('.arx').count():pg.click('.arx');pg.wait_for_timeout(200)
                elif pg.locator('#gW').count():pg.locator('#ov').click(position={'x':4,'y':4});pg.wait_for_timeout(200)
                else:fails.append('écran inconnu: '+t[:80]);pg.evaluate("document.getElementById('ov').hidden=true")
            continue
        pg.wait_for_timeout(380)
        if not pg.is_hidden('#ov'):continue
        r=st(pg)
        if len(r['team'])>5:fails.append('plus de 5')
        # invariants fatigue / délaissement
        fz=r.get('fz') or {};ko=r.get('ko') or {};idl=r.get('idle') or {};left=[d['c'] for d in r.get('left') or []]
        if any(v<0 or v>2 for v in fz.values()):fails.append(f'fatigue hors bornes {fz}')
        if any(fz.get(c,0)!=2 for c in ko if ko[c]):fails.append(f'surmené sans 2 flammes {fz} {ko}')
        nd=2 if len(r['team'])>2 else 1
        if len(r['team'])>1 and any(len((r.get('ot') or {}).get(c,[]))>=nd for c in r['team'] if fz.get(c)):fails.append(f'flammes pas éteintes {fz} {r.get("ot")}')
        if any(idl.get(c,0)>=10 for c in r['team']):fails.append(f'aurait dû partir {idl}')
        if set(left)&(set(r['team'])|set(r.get('reserve',[]))|{d['c'] for d in r['dead']}):fails.append('parti encore présent')
        if r.get('gone'):fails.append('départ en attente hors message')
        if r.get('evq'):fails.append(f'évolution en attente {r["evq"]}')
        for c_ in r['team']:
            w_=sum(1 for l in r['log'] if l['c']==c_ and l['r']=='V' and not l.get('sulk'))+(r.get('pb') or {}).get(c_,0);l_=(r.get('lin') or {}).get(c_);sk_=(r.get('skin') or {}).get(c_,0);ep=(r.get('evp') or {}).get(c_,0)
            if ep and (not l_ or sk_!=[x for x in l_['s'][:[3,5,7].index(ep)+1] if x>=0][-1]):fails.append(f'skin {c_} {ep} {l_} {sk_}')
            if ep and ep<max([p_ for p_ in (3,5,7) if p_<=w_] or [0]) and not (r['log'][0]['c']==c_ and r['log'][0]['r']=='D') and (r['log'][0].get('sv')!='mentor') and not any(l.get('sv')=='mentor' and l['r']=='D' and l['c']==c_ for l in r['log']):fails.append(f'palier {c_} w={w_} fait={ep}')
        ns=sum(1 for c in r['team'] if idl.get(c,0)>=8)
        bd=pg.locator('.fbad');bt=bd.inner_text() if bd.count() else ''
        if (str(ns) if ns else '')!=bt:fails.append(f'pastille {bt!r} vs {ns}')
        stats['epuises']=stats.get('epuises',0)+sum(1 for c in ko if ko[c]);stats['delaisses_vus']=stats.get('delaisses_vus',0)+ns
        # visites Équipe / fiche / Journal
        x=rnd.random()
        if x<.15 and r['team']:
            if pg.evaluate("matchMedia('(min-width:1024px)').matches"):  # PC : écran Équipe « Panorama »
                pg.click('.fb[data-p=team]');n=pg.locator('.pnw').count()
                if n!=len(r['team']):fails.append(f'cartes {n} vs {len(r["team"])}')
                c=r['team'][rnd.randrange(n)];pg.locator(f'.pnw[data-c={c}]').click();stats['fiches']+=1
                w=sum(1 for l in r['log'] if l['c']==c and l['r']=='V');wp=sum(1 for l in r['log'] if l['c']==c and l['r']=='V' and not l.get('sulk'))+(r.get('pb') or {}).get(c,0);tp=sum(1 for l in r['log'] if l['c']==c and l['r']=='V' and l.get('top'))
                if pg.inner_text('#fW')!=str(w) or pg.inner_text('#fT')!=str(tp):fails.append(f'stats {c}')
                s0=st(pg);bd=(s0.get('build') or {}).get(c,'');shy=bool((s0.get('shiny') or {}).get(c));stats['builds']=stats.get('builds',0)+1
                if not bd or pg.inner_text('#fBuild')!=bd:fails.append(f'build {c} {bd}')
                if (pg.locator(f'.pnw.leg[data-c={c}]').count()==1)!=(wp>=7):fails.append(f'légende {c} w={wp}')
                nr=1+(wp>=2)+(wp>=3)+(wp>=5)+(wp>=7)
                try:pg.wait_for_function("n=>document.querySelectorAll('.pnk.y').length===n",arg=nr,timeout=9000)  # un rang tout juste gagné s'allume après le filet d'or
                except Exception:fails.append(f"rangs {c} w={wp} vus={pg.locator('.pnk.y').count()}")
                if (pg.locator(f'.pnw.ko[data-c={c}]').count()==1)!=bool(len(r['team'])>1 and ko.get(c)):fails.append(f'épuisé {c}')
                if rnd.random()<.5:
                    pg.click('#pnB');used=(s0.get('bchg') or {}).get(c,0);can=wp>=5 or (wp>=2 and not used) or shy
                    if can!=(pg.locator('.pnl').count()==1):fails.append(f'palier {c} w={wp} used={used}')
                    if can:
                        nb=rnd.choice(['AP','Tank','Bruiser','Létalité','Tireur','On-hit','AD','Support','Enclume']);pg.locator(f'.pnl button[data-b="{nb}"]').click()
                        if nb!=bd:
                            uniq=not shy and wp<5
                            if uniq!=(pg.locator('button:has-text("Confirmer")').count()==1):fails.append(f'confirmation {c}')
                            if uniq:pg.click('button:has-text("Confirmer")')
                            stats['forges']=stats.get('forges',0)+1
                            if (st(pg).get('build') or {}).get(c)!=nb or pg.inner_text('#fBuild')!=nb:fails.append(f'forge {c} {nb}')
                        elif pg.locator('.pnl').count():fails.append('liste restée ouverte')
                if rnd.random()<.4:
                    pg.locator('.pnk').nth(rnd.randrange(5)).click()
                    if pg.locator('.pnp').count()!=1:fails.append('bulle du rang')
                if rnd.random()<.4:
                    pg.click('#fName');pg.fill('#nkIn',rnd.choice(['Bob','Le Boss','Ma puce','  ','Zz']));pg.press('#nkIn','Enter');stats['nicks']+=1
                pg.click('#fClose');continue
            pg.click('.fb[data-p=team]');n=pg.locator('.tlist .cw').count()
            if n!=len(r['team']):fails.append(f'cadres {n} vs {len(r["team"])}')
            k=rnd.randrange(n);c=r['team'][k];pg.locator('.tlist .cw').nth(k).click();stats['fiches']+=1
            w=sum(1 for l in r['log'] if l['c']==c and l['r']=='V');wp=sum(1 for l in r['log'] if l['c']==c and l['r']=='V' and not l.get('sulk'))+(r.get('pb') or {}).get(c,0);tp=sum(1 for l in r['log'] if l['c']==c and l['r']=='V' and l.get('top'))
            if pg.inner_text('#fW')!=str(w) or pg.inner_text('#fT')!=str(tp):fails.append(f'stats {c}')
            bd=(st(pg).get('build') or {}).get(c,'');stats['builds']=stats.get('builds',0)+1
            if not bd or pg.inner_text('#fBuild').upper()!=bd.upper():fails.append(f'build fiche {c} {bd}')
            leg=pg.locator('.fcard.leg').count()==1
            if leg!=(wp>=7):fails.append(f'légende {c} w={wp}')
            if rnd.random()<.5:
                pg.click('.frow[data-k=build]');pg.wait_for_timeout(120)
                used=(st(pg).get('bchg') or {}).get(c,0)
                can=wp>=5 or (wp>=2 and not used) or bool((st(pg).get('shiny') or {}).get(c))  # shiny : build à volonté dès l'arrivée (20/12)
                if can!=(pg.locator('.bscr').count()==1):fails.append(f'palier {c} w={w} used={used}')
                if can:
                    nb=rnd.choice(['AP','Tank','Bruiser','Létalité','Tireur','On-hit','AD','Support','Enclume'])
                    if nb!=bd:
                        pg.locator(f'.brw[data-b="{nb}"]').click();pg.click('#bOk');pg.wait_for_timeout(150)
                        if pg.locator('button:has-text("Confirmer")').count():pg.click('button:has-text("Confirmer")')
                        pg.wait_for_selector('#fBuild');stats['forges']=stats.get('forges',0)+1
                        if (st(pg).get('build') or {}).get(c)!=nb or pg.inner_text('#fBuild')!=nb:fails.append(f'forge {c} {nb}')
                    else:pg.click('#bBack')
            if rnd.random()<.35:
                pg.click('.frow[data-k=skin]');stats['skins']=stats.get('skins',0)+(pg.locator('.ftoast').count()==1)
                sk=(st(pg).get('skin') or {}).get(c,0)
                if sk and f'_{sk}.webp' not in pg.get_attribute('.fpic','style') and 'blob:' not in pg.get_attribute('.fpic','style'):fails.append('skin non appliqué '+c)
            if rnd.random()<.4:
                pg.click('#fName');pg.fill('#nkIn',rnd.choice(['Bob','Le Boss','Ma puce','  ','Zz']));pg.press('#nkIn','Enter');stats['nicks']+=1
            pg.click(rnd.choice(['#fBack','#fClose']))
            if not pg.is_hidden('#ov'):pg.click('.thead .close')
            continue
        if x<.22:
            pg.click('.fb[data-p=journal]');stats['journal']+=1
            nl=pg.locator('.log li').count()
            if nl!=min(80,len(r['log'])):fails.append(f'journal {nl} vs {len(r["log"])}')
            pg.click('[data-t=grave]');ng=pg.locator('.tomb').count()
            if ng!=len(r['dead'])+len(r.get('left') or []):fails.append('cimetière')
            pg.click('.sheet .close');continue
        if x<.24:pg.reload();stats['reload']+=1;pg.wait_for_timeout(500);continue
        if x<.4 and srv.sacL(pg):srv.sac(pg,rnd.choice(list(srv.sacL(pg))));stats['pastilles']=stats.get('pastilles',0)+1;pg.wait_for_timeout(200);continue
        # réserve affichée = réserve sauvegardée
        nk=len([k for k in ['relance','bouclier','grace','choix','stratege','etendard'] if bon(pg,k)])+(len(st(pg).get('obj') or {}) if pg.locator('#sac').count() else 0)
        nb_=len(srv.sacL(pg))
        if nb_!=nk:fails.append(f"pastilles {nb_} vs {nk}")
        if pg.locator('#cur').count()==0:
            fails.append('pas de #cur: g=%d team=%d camps=%s resv=%d home=%s'%(r['wins']+r['losses'],len(r['team']),r.get('camps'),len(r.get('reserve',[])),pg.is_visible('#home')));pg.screenshot(path=SHOTS+'/dbg.png');return
        pg.click('#cur')
        if pg.locator('#gW').count()==0:continue
        if pg.locator('#evStr').count() and rnd.random()<.6:pg.click('#evStr');pg.wait_for_timeout(250);continue
        if pg.locator('.band,.arb').count():stats['bandeaux']=stats.get('bandeaux',0)+1
        if pg.locator('.pk').count():
            ok_=pg.locator('.pk:not(.ko):not(.fog):not(.off)');n_=ok_.count()
            if n_==0:fails.append('aucun champion jouable')
            fav=ok_.first if rnd.random()<.7 else ok_.nth(rnd.randrange(n_))
            fav.click()
            if pg.locator('.pk.ko').count():
                pg.locator('.pk.ko').first.click(force=True);stats['clics_epuises']=stats.get('clics_epuises',0)+1
                if pg.locator('.pk.ko[aria-pressed=true]').count():fails.append('épuisé sélectionné')
            if pg.locator('.allko,.arb:has-text("Cordée surmenée")').count():stats['tous_epuises']=stats.get('tous_epuises',0)+1
            if pg.locator('.pk.fog,.pk.off').count():
                pg.locator('.pk.fog,.pk.off').first.click(force=True)
                if pg.locator('.pk.fog[aria-pressed=true],.pk.off[aria-pressed=true]').count():fails.append('champion grisé sélectionné')
                stats['contraintes']=stats.get('contraintes',0)+1
            ch=pg.locator('.pk[aria-pressed=true]').get_attribute('data-c');rb=st(pg)
            if (rb.get('ko') or {}).get(ch) and not pg.locator('.allko,.arb:has-text("Cordée surmenée")').count():fails.append(f'joue un épuisé {ch}')
        rb_=st(pg);g0=len([l for l in rb_['log'] if l['r'] in 'VD'])
        y=rnd.random();pg.click('#gT' if y<.2 else '#gW' if y<.83 else '#gL');pg.wait_for_timeout(450)
        r2=st(pg);lv=[l for l in r2['log'] if l['r'] in 'VD'][:1]
        # une défaite attend d'abord la confirmation : on ne vérifie le skin noté que si une game vient vraiment d'être ajoutée
        if lv and r2['log'][0] is not None and len([l for l in r2['log'] if l['r'] in 'VD'])>g0:
            e0=lv[0];g_=(3 if e0.get('top') else {2:2}.get(e0.get('pl'),None)) if e0['r']=='V' else 0
            if r2['or']-rb_.get('or',0)!=(g_ if g_ is not None else e0.get('or')) :fails.append(f"or {rb_.get('or')} -> {r2['or']} {e0}")
            stats['or']=stats.get('or',0)+r2['or']-rb_.get('or',0);want=(r2.get('skin') or {}).get(e0['c'],0)
            if e0.get('evo'):want=e0['sk'] if e0['evo'][2]==want else -1  # évolution à cette game : elle a été jouée avec l'ancien skin
            if e0.get('sk')!=want:fails.append(f"skin non noté {e0} / {want}")
            else:stats['sk_notes']=stats.get('sk_notes',0)+1
            if pg.is_hidden('#ov') and pg.locator(f'#mtnIn .nd[data-g="{e0["h"]}"] img').count():
                src=pg.get_attribute(f'#mtnIn .nd[data-g="{e0["h"]}"] img','src') or ''
                k='FiddleSticks' if e0['c']=='Fiddlesticks' else e0['c']
                if src.startswith('blob:') and str(want) in ((r2.get('ux') or {}).get(e0['c']) or {}):stats['ronds_instables']=stats.get('ronds_instables',0)+1
                elif (want and not src.endswith(f"skins/t/{e0['c']}_{want}.webp") and not src.endswith(f"img/{e0['c']}.webp")) or (not want and not src.endswith(f"img/{e0['c']}.webp")):fails.append(f'médaillon {src} / {e0}')
        if lv and lv[0].get('sulk'):stats['retrouvailles']=stats.get('retrouvailles',0)+1
    fails.append('run trop long seed %d'%seed)
SND=os.environ.get('NZSND')=='1'
INV=os.environ.get('NZINV')=='1'  # NZINV=1 : runs complets avec l'invocation (raretés, appâts, shiny)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for vp in ([(1440,900)] if os.environ.get('NZVP')=='1440' else [(390,844),(360,640)]):  # NZVP=1440 : runs complets sur PC
        ctx=b.new_context(viewport={'width':vp[0],'height':vp[1]},has_touch=True);routes(ctx,ev=True,inv=INV,evo=True);ctx.add_init_script('window.__nzEvoFast=20')
        if INV:ctx.add_init_script('window.__nzInvFast=1;window.__nzPasse=1')
        if SND:ctx.add_init_script("window.__nzSnd=[];localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":true,\"vib\":false,\"amb\":true,\"vs\":80,\"va\":50}')")
        else:ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.set_default_timeout(3000);pg.goto(URL)
        for s in range(3 if vp[0]==360 else 5):
            _t=time.time();run_one(pg,s*7+vp[0],vp);stats['runs']+=1;print('run',stats['runs'],vp,'%d s'%(time.time()-_t),len(fails),'échec(s)',flush=True)
        if SND:
            L=pg.evaluate("window.__nzSnd.map(x=>x[0])");
            for k in set(L):stats['son '+k]=stats.get('son '+k,0)+L.count(k)
            if L.count('feu')-L.count('-feu') not in (0,1):fails.append('feu allumé/éteint : %d/%d'%(L.count('feu'),L.count('-feu')))
            if 'amb' not in L:fails.append('ambiance jamais lancée')
        nb=pg.evaluate("(JSON.parse(localStorage.getItem('nuzlocke-arena-pantheon')||'{}').runs||[]).map(x=>x.n)")
        if nb!=sorted(set(nb),reverse=True) or len(nb)!=(3 if vp[0]==360 else 5):fails.append(f'Panthéon {vp[0]} : numéros {nb}')
        if errs:fails.append('erreurs JS '+str(errs[:3]))
        ctx.close()
    b.close()
print(stats);print('ÉCHECS',fails[:10]) if fails else print('AUCUN ÉCHEC');sys.exit(1 if fails else 0)
