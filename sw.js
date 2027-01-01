/* Nuzlocke Arena : fonctionnement hors connexion.
   Page : réseau d'abord (pour recevoir les mises à jour), cache sinon.
   Fichiers de l'appli, polices, sons (snd/, mis en cache dès l'installation) : cache d'abord.
   Illustrations de skins (serveurs de Riot) : cache d'abord, 400 images gardées au maximum.
   Skins rangés dans le jeu (skins/) : cache d'abord, dans nz-pack (rempli en arrière-plan par la page), jamais vidé.
   Vidéos d'invocation (vid/) : cache d'abord, dans nz-vid (rempli en arrière-plan par la page), jamais vidé.
   Les autres jeux partagent la même adresse : on n'efface QUE les caches de Nuzlocke, qui commencent tous par « nz- » (30/12). */
const V='nz-v51',SK='nz-skins',PACK='nz-pack',VID='nz-vid',MAX=400,SND=['win','top','lose','cap','start','camp','palier','over','tap','card','jopen','jtab','jclose','team','skin','nick','swap','forge','reroll','amb','vent','feu','flip1','flip2','flip3','flip4','flip5','flip6','shiny','pacte','mentor','fil','fil-rang','ar-v','ar-t','ar-d','ar-sort','ar-roi','ar-foule','depart','lettre','va','revient','ad-herse','ad-braise','ad-bouclier','as-arc','as-bois','as-chaine','as-metal','as-grave','as-forge'].map(n=>'snd/'+n+'.mp3'),SHELL=['./','index.html','tel.html','manifest.webmanifest','skins.json','icon-192.png','icon-512.png','img/montagne-v1.webp','img/drapeau-v1.webp',...['livre','livre-g','livre-d','livre-tel','livre-g-tel','livre-d-tel'].map(n=>'img/livre/'+n+'.webp'),'img/dos-inconnu.webp','img/camp-v1.webp','img/camp-feu-v1.webp','img/sommet-v1.webp','evo.js','lignees.json','lettres.json',...['terre','terre-devant','neige','neige-devant','corde','bout','noeud','mousqueton'].map(n=>'img/renc/chute-'+n+'.webp'),...['terre','neige','lanterne','crochet','lettre','feuille'].map(n=>'img/renc/depart-'+n+'.webp'),...['ap','tank','bruiser','letalite','tireur','onhit','ad','support','enclume'].map(n=>'img/build/'+n+'.webp'),...['pacte','defi','relance','bouclier','bouclier-grand','grace','choix','stratege','etendard','recon','surprise','voyageur','mentor','brouillard','fat0','fat1','fat2','fat3','fatigue','maigre','dette','impose'].map(n=>'img/ev/'+n+'.webp'),...['terre','neige','visages-terre','visages-neige','etoile','etoile-or'].map(n=>'img/renc/mentor-'+n+'.webp'),...['terre','neige','herse','marches-terre','marches-neige'].map(n=>'img/renc/arene-'+n+'.webp'),'img/renc/pacte-terre.webp','img/renc/pacte-feu-terre.webp','img/renc/pacte-feu-neige.webp','img/renc/pacte-yeux.webp','img/renc/pacte-neige.webp','img/renc/defi-terre.webp','img/renc/defi-neige.webp',...['terre','neige','visages-terre','visages-neige','lanterne'].map(n=>'img/renc/voyageur-'+n+'.webp'),'img/ev/de.webp',...['couronne','arbre','sac-ferme','sac-ouvert','med-bronze','med-argent','med-or','casque-1','casque-2','casque-3','casque-4','casque-5'].map(n=>'img/ic/'+n+'.webp'),'img/renc/armurerie.webp','img/renc/legende-pierre.webp',...['ap','tank','bruiser','letalite','tireur','onhit','ad','support','enclume','chaine-onhit','chaine-support','clou','marteau'].map(n=>'img/renc/arme/'+n+'.webp'),...SND];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL.map(u=>new Request(u,{cache:'reload'})))));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('nz-')&&x!==V&&x!==SK&&x!==PACK&&x!==VID).map(x=>caches.delete(x))))
  /* 21/12 : anciennes vidéos verticales (vid/inv-*.webm) retirées du cache, remplacées par les 16:9 ; vid/inv16b-*.webm = son coupé en fondu après l'éclair */
  .then(()=>caches.open(VID)).then(c=>c.keys().then(k=>Promise.all(k.filter(r=>!r.url.includes('/vid/inv16b-')).map(r=>c.delete(r)))))
  /* 22/12 : skins/c (720×405) retiré du cache, remplacé par skins/p (1280×720) */
  .then(()=>caches.open(PACK)).then(c=>c.keys().then(k=>Promise.all(k.filter(r=>r.url.includes('/skins/c/')).map(r=>c.delete(r))))).catch(()=>{}).then(()=>self.clients.claim()))});
async function trim(){const c=await caches.open(SK),k=await c.keys();for(let i=0;i<k.length-MAX;i++)await c.delete(k[i])}
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(u.hostname==='ddragon.leagueoflegends.com'){
    e.respondWith(caches.open(SK).then(c=>c.match(r.url).then(m=>m||fetch(r.url,{mode:'cors'}).then(res=>{if(res.ok){c.put(r.url,res.clone()).then(trim)}return res}))));return}
  if(u.origin===location.origin&&u.pathname.includes('/skins/')&&!u.pathname.endsWith('liste.json')){
    e.respondWith(caches.open(PACK).then(c=>c.match(r.url).then(m=>m||fetch(r).then(res=>{if(res.ok)c.put(r.url,res.clone());return res}))));return}
  if(u.origin===location.origin&&u.pathname.includes('/vid/')&&!r.headers.has('range')){
    e.respondWith(caches.open(VID).then(c=>c.match(r.url).then(m=>m||fetch(r).then(res=>{if(res.ok&&res.status===200)c.put(r.url,res.clone());return res}))));return}
  const page=r.mode==='navigate'||u.pathname.endsWith('/index.html')||u.pathname.endsWith('/skins.json')||u.pathname.endsWith('/lignees.json');
  if(page){e.respondWith(fetch(r).then(res=>{const c=res.clone();caches.open(V).then(x=>x.put(r,c));return res}).catch(()=>caches.match(r).then(m=>m||caches.match('index.html'))));return}
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok||res.type==='opaque'){const c=res.clone();caches.open(V).then(x=>x.put(r,c))}return res})));
});
