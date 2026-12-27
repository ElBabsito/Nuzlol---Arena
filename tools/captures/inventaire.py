import sys,os,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('NZFONTS','');os.environ['NZROOT']=R;os.environ.setdefault('NZSHOTS','/tmp/captures');os.makedirs(os.environ['NZSHOTS'],exist_ok=True)
sys.argv=[R+'/tools/film/essai.py']+sys.argv[1:];exec(open(R+'/tools/film/essai.py').read())
W,H=1920,1080;only=sys.argv[1:]
SRC=open(os.environ.get('NZHTML',R+'/index.html')).read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";assert M in SRC
HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
def ev(e): return lambda r:r.update(ev=dict(g=r['wins']+r['losses']+1,**e))
def noev(r): r.pop('ev',None)
def dead(r):
    noev(r);r['dead']=[{'c':'Ahri','t':'12/12'},{'c':'Thresh','t':'14/12'},{'c':'Zed','t':'15/12'}];r['left']=[{'c':'Lux','t':'16/12','h':14}]
    r['log'][2].update(r='D',c='Ahri');r['log'][5].update(top=1)
J="document.querySelector('.fb[data-p=journal]').click()";O_="document.querySelector('.fb[data-p=opts]').click()"
S=[('00-montagne',7,noev,None),
('01-game',6,noev,'gameMenu()'),
('02-game-pacte',8,ev({'k':'pact','st':1,'x':{'k':'bouclier','p':'epuis','c':'Yasuo'}}),'gameMenu()'),
('03-game-defi',11,ev({'k':'defi','st':1,'d':{'id':'fatigue','c':'Brand'}}),'gameMenu()'),
('04-game-brouillard',7,ev({'k':'surp','st':1,'s':'brouillard','fog':'Leona'}),'gameMenu()'),
('05-game-stratege',9,lambda r:(noev(r),r['bon'].update(stratege=1),r.update(ko={'Brand':1},idle={'Leona':8})),'gameMenu()'),
('06-stratege',9,lambda r:(noev(r),r['bon'].update(stratege=1)),'openStratege()'),
('07-defaite',7,lambda r:(noev(r),r.update(bon={})),'lose()'),
('08-top1',7,noev,"gains({c:S.run.active,sk:0},[{s:'top',k:'relance',n:1}],()=>{})"),
('09-defi-reussi',7,noev,"gains({c:S.run.active,sk:0},[{s:'defi',k:'relance',n:1}],()=>{})"),
('10-defi-echoue',7,noev,"gains({c:S.run.active,sk:0},[{s:'defi',k:'bouclier',n:-1}],()=>{})"),
('11-brouillard-leve',7,noev,"gains({c:S.run.active,sk:0},[{s:'fog',k:'relance',n:1}],()=>{})"),
('12-capture-reussie',7,noev,"modal('Capture réussie','Ahri',nm('Ahri'),nm('Ahri')+' rejoint ta cordée.',[{t:'Continuer',cls:'big'}])"),
('13-bonus',7,noev,"openSac('bouclier')"),
('14-reconciliation',12,lambda r:(noev(r),r.update(bon={'recon':1},idle={'Leona':8,'Jinx':9})),"openSac('recon')"),
('15-depart',12,lambda r:(noev(r),r.update(gone=['Brand'])),'goneMsg()'),
('16-fiche-game',7,noev,'gameInfo(4)'),
('17-journal-carnet',21,dead,J),
('18-journal-cimetiere',21,dead,J+";document.querySelector('[data-t=grave]').click()"),
('19-pantheon',21,dead,J+";document.querySelector('[data-t=pan]').click()"),
('20-pantheon-run',21,dead,"openRun(2)"),
('21-souvenir',21,dead,"openSouv(2)"),
('22-options',7,noev,O_),
('23-abandonner',7,noev,O_+";document.querySelector('#quit').click()"),
('24-exporter',7,noev,'openExport()'),
('25-importer',7,noev,'openImport()'),
('26-chute',24,lambda r:(noev(r),r.update(team=[],active=None,dead=[{'c':'Garen','t':'x'}])),'S.run.archived=0;postCapture()'),
('27-sommet',51,noev,'S.run.archived=0;afterGame()'),
('28-shiny-build',7,noev,"shinyBuild('Ahri',()=>{})"),
('29-shiny-skin',7,noev,"shinySkin('Ahri',()=>{})"),
('30-accueil',0,None,None),
('31-duo',0,None,'DUO'),
('32-starter',0,None,'START'),
('33-camp',11,lambda r:(noev(r),r.update(camps=[],reserve=['Ahri','Lux'])),'openCamp()'),
('40-pacte',8,ev({'k':'pact','st':0,'o':[{'k':'bouclier','p':'epuis','c':'Yasuo'},{'k':'relance','p':'fatigue'},{'k':'etendard','p':'dette'}]}),'openPact()'),
('41-defi',11,ev({'k':'defi','st':0,'o':[{'id':'zero','cs':['Leona']},{'id':'fatigue','c':'Brand'}]}),'openDefi()'),
('42-voyageur',7,None,'openVoy()'),
('43-mentor',7,ev({'k':'surp','st':0,'s':'mentor'}),'openMent()'),
('50-ar',9,lambda r:(noev(r),r.update(bon={'stratege':1},ko={'Brand':1},idle={'Leona':8},fz={'Yasuo':2,'Brand':2})),'gameMenu()'),
('51-ar-neige-defi',35,ev({'k':'defi','st':1,'d':{'id':'fatigue','c':'Brand'}}),'gameMenu()'),
('52-ar-perte',9,noev,"gameMenu();document.querySelector('#gL').click()"),
('53-ar-duo',2,lambda r:(noev(r),r.update(team=['Garen','Yasuo'])),'gameMenu()'),
('54-ar-pacte',8,lambda r:(ev({'k':'pact','st':1,'x':{'k':'bouclier','p':'epuis','c':'Yasuo'}})(r),r['bon'].update(stratege=1)),'gameMenu()'),
('34-equipe',9,noev,"openTeam()"),
]
def pan():
    a=run(38);a.pop('ev');a.update(n=1,archived=1,team=[],dead=[{'c':c,'t':'x'} for c in T]);
    b=run(51);b.pop('ev');b.update(n=2,archived=1,top1=4);b['log'][3]['top']=1
    return {'next':4,'runs':[{'n':2,'st':'sum','end':'20/12','r':b},{'n':1,'st':'fall','end':'16/12','r':a}]}
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for n,g,f,js in S:
        if only and not any(n.startswith(o) for o in only): continue
        c=b.new_context(viewport={'width':W,'height':H},service_workers='block',reduced_motion='no-preference');srv.routes(c,ev=True,evo=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:print(n,'JS',e))
        pg.goto('http://127.0.0.1:8765/index.html')
        r=run(g) if g else None
        if r and f: f(r)
        pg.evaluate("([r,k])=>{localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}));localStorage.setItem('nuzlocke-arena-pantheon',JSON.stringify(k))}",[r,pan()]);pg.reload();pg.wait_for_timeout(900)
        try:
            if js in('DUO','START'):
                pg.click('#start');pg.wait_for_timeout(700)
                if js=='DUO':
                    for i in (1,2):
                        pg.click('.cw >> nth=0');pg.wait_for_timeout(900)
                        if not pg.is_enabled('#pkOk'):
                            pg.click('#pkOk',force=True);pg.wait_for_timeout(2500);pg.click('.cw >> nth=1')
                        pg.click('#pkOk');pg.wait_for_timeout(900)
            elif js: pg.evaluate("s=>window.__E(s)",js)
        except Exception as e: print(n,str(e)[:300])
        pg.wait_for_timeout(1100);pg.screenshot(path=f'{OUT}/{n}.png');c.close()
    b.close()
