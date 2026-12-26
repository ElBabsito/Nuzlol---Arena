/* ===== LIVRE DES LIGNÉES (maquette du 26/12, pas dans le jeu) =====
   DEX = {champion:{v,t,g:[skins obtenus],i:[[skin,cause,skin d'avant,élément]]}} ; ici rempli par la maquette. */
let DEX=window.__DEX||{},DXS={p:0,q:'',f:false,c:null};
const DXG='<svg class="ro" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 1l10 11-10 11L2 12z" fill="#C4503F" stroke="#FFC2B4" stroke-width="1.500"/><path d="M13 2l-3.500 7 4.500 3-4 10" fill="none" stroke="#3A0D08" stroke-width="2"/></svg>';
const dxL=c=>LIN[c]?LIN[c].l:[],dxT=c=>new Set(dxL(c).flatMap(z=>[...z.s,...(z.b?[z.b[1]]:[])]).filter(s=>s>=0)),dxN=c=>{const T=dxT(c);return[(DEX[c]?DEX[c].g:[]).filter(s=>T.has(s)).length,T.size]};
async function dexOpen(c){
  await loadLin();await loadSkins();const st=evScr(),e=v=>`calc(${v}*var(--e))`,ph=document.documentElement.classList.contains('ph'),box=(x,y,W,H)=>`left:${e(x)};top:${e(y)};width:${e(W)};height:${e(H)}`;
  const G=ph?{x:-130,w:2180,y:132,h:880,C:6,R:3,f:33,px:46}:{x:100,w:1720,y:146,h:856,C:5,R:4,f:25,px:42};const PW=G.w/2;
  const NOMS=Object.keys(LIN).sort((a,b)=>nm(a).localeCompare(nm(b),'fr')),N0=s=>s.normalize('NFD').replace(/[^a-zA-Z]/g,'').toLowerCase();
  const tot=NOMS.reduce((a,x)=>{const n=dxN(x);return[a[0]+n[0],a[1]+n[1],a[2]+(DEX[x]?1:0)]},[0,0,0]);
  const liste=()=>NOMS.filter(x=>(!DXS.f||DEX[x])&&(!DXS.q||N0(nm(x)).includes(N0(DXS.q)))),K=G.C*G.R;let L=liste();
  const cad='<div class="cad"><i></i><i></i><i></i><i></i></div>';
  const vg=(x,i)=>{const d=DEX[x],[a,b]=dxN(x),cw=(PW-2*G.px)/G.C,rh=(G.h-(ph?84:92))/G.R,X=G.px+(i%G.C)*cw,Y=(ph?42:44)+Math.floor(i/G.C)*rh,H=rh-(ph?64:52),W=Math.min(cw-22,H*.92),s=d&&a?d.g.filter(s=>dxT(x).has(s)).pop():0;
    return `<button class="vg ${!d?'no':a===b?'ok':''}" data-c="${esc(x)}" aria-label="${esc(nm(x))}${d?`, ${a} sur ${b}`:', jamais joué'}" style="--f:${e(G.f)};${box(X+(cw-W)/2,Y,W,rh-12)}"><span style="width:100%;height:${e(H)}"><i style="background-image:url('skins/l/${esc(x)}_${s}.webp')"></i>${d?`<em>${a} / ${b}</em>`:''}</span>${d&&d.i.length?DXG:''}<b>${esc(nm(x))}</b></button>`};
  const page=(n,g)=>`${cad}${L.slice(n*K,n*K+K).map(vg).join('')}${!L.length&&g?'<p class="vide">Aucun champion</p>':''}<div class="fo">${n+1}</div>`;
  const der=()=>Math.max(0,Math.ceil(L.length/K/2)-1);
  /* pages d'un champion */
  const nom=(c,n)=>evCourt(c,n)||'Classique',fr=(W,H,z,k)=>pnFrame(W,H,z,k).replace(/<path fill="url\(#pnfleg\)"[^>]*\/>/,'');
  const gauche=c=>{const d=DEX[c],[a,b]=dxN(c),s=d&&a?d.g.filter(s=>dxT(c).has(s)).pop():0,W=ph?390:380,H=ph?480:470,x=(PW-W)/2,ins=d?d.i:[];
    return `${cad}<div class="pv calme"><h2 class="tn" style="left:${e(40)};right:${e(40)};width:auto;top:${e(48)}"><span>${esc(nm(c))}</span></h2>
    <button class="ct gc${d?'':' no'}" ${d?`data-pl="${s}"`:''} aria-label="${esc(d?nom(c,s):'Jamais joué')}" style="${box(x,130,W,H)}"><span><i style="background-image:url('skins/l/${esc(c)}_${s}.webp');background-position:center 10%"></i>${fr(W,H,.85,d&&a===b?'leg':'or')}</span></button>
    <p class="sl" style="left:0;right:0;top:${e(130+H+16)};color:${d?'var(--gold2)':'#7D86A0'}">${d?`${a} / ${b} évolutions`:'Jamais joué'}</p>
    ${d?`<div class="dst" style="left:0;right:0;top:${e(130+H+72)}"><span title="Victoires" aria-label="${d.v} victoires"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M4 4l11 11M20 4L9 15M6 13l5 5M18 13l-5 5M8 16l-4 4M16 16l4 4" stroke-linecap="round"/></svg>${d.v}</span><span title="1res places" aria-label="${d.t} premières places">${CROWN}${d.t}</span></div>`:''}
    ${ins.length?`<div class="ins" style="left:0;right:0;top:${e(130+H+122)}">Instables ${ins.map((q,k)=>`<span title="${esc(nom(c,q[0]))} · ${EVR[q[1]][0]}"><canvas width="180" height="180" data-i="${k}"></canvas>${DXG}</span>`).join('')}</div>`:''}</div>`};
  let ND=[];
  const droite=c=>{const A=dxL(c),n=A.length,d=DEX[c],a=s=>!!d&&d.g.includes(s),bb=A.some(z=>z.b),V0=(PW-70)/n,PX=Math.min(n<3?330:ph?330:280,V0),cx=PW/2,W=Math.min(ph?116:112,bb?PX*.46:PX-26),H=W*1.52,dx=W/2+4,pas=(G.h-250)/3,RY=[2,1,0].map(k=>104+k*pas),col=i=>cx+(i-(n-1)/2)*PX,yb=G.h-92;
    const nd=[],ar=[],key={};
    A.forEach((z,i)=>{let av=null;[0,1,2].forEach(k=>{if(z.s[k]<0)return;let x=col(i);
      if(k===0&&z.c){const gr=A.map((q,j)=>j).filter(j=>A[j].c&&A[j].s[0]===z.s[0]);if(gr.length>1){x=gr.reduce((q,j)=>q+col(j),0)/gr.length;if(key[z.s[0]]){av=key[z.s[0]];return}}}
      const V=z.b&&z.b[0]===k?[[z.s[k],-dx],[z.b[1],dx]]:[[z.s[k],0]];let nx=null;
      V.forEach(([s,q])=>{const o={s,k,i,x:x+q,y:RY[k],ok:a(s),av:av?av.s:0,el:q>0?z.b[2]:z.e[k]};nd.push(o);ar.push([av||{x:cx,y:yb,r:1,ok:!!d},o]);if(!nx||o.ok)nx=o});
      if(V.length>1&&!nx.ok)nx={...nx,x};if(k===0&&z.c)key[z.s[0]]=nx;av=nx})});
    ND=nd;const top=A.map((z,i)=>Math.min(...nd.filter(o=>o.i===i).map(o=>o.y),RY[0])),pth=([a,b])=>{const y0=a.r?a.y:a.y+6,y1=b.y+H-4;return Math.abs(a.x-b.x)<2?`M${a.x} ${y0}V${y1}`:`M${a.x} ${y0}C${a.x} ${(y0+y1)/2-(a.r?14:0)} ${b.x} ${(y0+y1)/2+(a.r?14:0)} ${b.x} ${y1}`};
    const etat=z=>{const q=z.s.filter(s=>s>=0),k=q.filter(a).length;return k===q.length&&(!z.b||a(z.b[1]))?' fi':k?' en':''};
    return `${cad}<div class="pv calme"><svg class="th" viewBox="0 0 ${PW} ${G.h}"><defs><linearGradient id="pvG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FBEDBE"/><stop offset=".5" stop-color="#D5AF55"/><stop offset="1" stop-color="#8A6628"/></linearGradient></defs>${ar.slice().sort((a,b)=>a[1].ok-b[1].ok).map(q=>`<g>${q[1].ok?`<path class="o" d="${pth(q)}"/><path class="q" d="${pth(q)}"/><path class="g" d="${pth(q)}"/><path class="hit" data-h="${nd.indexOf(q[1])}" d="${pth(q)}"/>`:`<path class="z" d="${pth(q)}"/>`}</g>`).join('')}</svg>
    ${A.map((z,i)=>`<div class="he${etat(z)}" style="left:${e(col(i)-PX/2+4)};width:${e(PX-8)};height:${e(66)};top:${e(top[i]-74)};font-size:${e(ph?29:26)}">${esc(z.n.replace(/^Lignée\s+/,''))}</div>`).join('')}
    ${nd.map((o,j)=>o.ok?`<button class="ct mi" data-j="${j}" aria-label="${esc(nom(c,o.s))}, voir en grand" title="${esc(nom(c,o.s))}" style="${box(o.x-W/2,o.y,W,H)}"><span><i style="background-image:url('skins/l/${esc(c)}_${o.s}.webp');background-position:center 10%"></i>${fr(W,H,.38,'or')}</span></button>`:`<div class="ct dc" style="${box(o.x-W/2,o.y,W,H)}"><span><i style="background-image:url('img/dos-inconnu.webp');background-position:center"></i>${fr(W,H,.38,'or')}</span></div>`).join('')}
    ${nd.map((o,j)=>o.ok?`<button class="gm mi" data-g="${j}" aria-label="Revoir l'évolution : ${esc(nom(c,o.s))}" title="Voir l'évolution" style="${box(o.x-19,o.y+H-3,38,38)}"><svg viewBox="0 0 100 100" aria-hidden="true"><path d="M50 3L97 50 50 97 3 50z" fill="#120C04"/><path d="M50 10L90 50 50 90 10 50z" fill="url(#pvG)" stroke="#FBEDBE" stroke-width="2"/><path d="M42 33l24 17-24 17z" fill="#2A1C05"/></svg></button>`:'').join('')}
    <span class="ra" style="${box(cx-42,yb-10,84,84)};background-image:url('${pUrl(c,0)}');${d?'':'filter:grayscale(1) brightness(.3)'}"></span></div>`};
  st.innerHTML=`<div class="dx"><div class="bg"></div><h1 class="tn"><span>Livre des lignées</span></h1><p class="cpt"><b>${tot[0]}</b> évolutions sur ${tot[1].toLocaleString('fr').replace(/\s/g,'\u00a0')} · <b>${tot[2]}</b> champions sur ${NOMS.length}</p>
  <div class="ou" style="left:${e(Math.max(G.x,ph?-190:0)-(ph?0:40))}"><input type="search" id="dxq" placeholder="Un champion…" aria-label="Chercher un champion" autocomplete="off" value="${esc(DXS.q)}"><button class="fi" id="dxf" aria-pressed="${DXS.f}">Commencés</button></div>
  <div class="liv" style="${box(G.x,G.y,G.w,G.h)}"><div class="cuir"></div><div class="tr g"></div><div class="tr d"></div><div class="pag g"></div><div class="pag d"></div></div>
  <button class="fl" id="dxa" aria-label="Pages précédentes" style="left:${e(G.x-86)};top:${e(G.y+G.h/2-55)}"><svg viewBox="0 0 24 40" fill="none" stroke="currentColor" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"><path d="M17 5L6 20l11 15"/></svg></button>
  <button class="fl" id="dxb" aria-label="Pages suivantes" style="left:${e(G.x+G.w+22)};top:${e(G.y+G.h/2-55)}"><svg viewBox="0 0 24 40" fill="none" stroke="currentColor" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"><path d="M7 5l11 15L7 35"/></svg></button>
  <div class="abc" style="top:${e(G.y+G.h+24)}"></div><button class="fx" id="dxX" aria-label="Fermer" style="${ph?`right:${e(-190)}`:''}">${pnSv('<path d="M6 6l12 12M18 6L6 18"/>')}</button></div>`;
  const liv=st.querySelector('.liv'),PG=liv.querySelector(':scope>.pag.g'),PD=liv.querySelector(':scope>.pag.d'),ABC=st.querySelector('.abc');let busy=false;
  const cont=()=>DXS.c?[gauche(DXS.c),droite(DXS.c)]:[page(DXS.p*2,true),page(DXS.p*2+1)];
  const fit=()=>{const f=(t,w,m)=>{let z=100;t.style.fontSize='';const b=parseFloat(getComputedStyle(t).fontSize);while(t.scrollWidth>w()&&z>m)t.style.fontSize=b*(z-=4)/100+'px'};liv.querySelectorAll('.vg>b').forEach(t=>f(t,()=>t.clientWidth,58))};
  const lie=()=>{const c=DXS.c,O=c?NOMS.filter(x=>!DXS.f||DEX[x]):null;fit();
    st.querySelector('#dxa').disabled=c?O.indexOf(c)<=0:DXS.p<=0;st.querySelector('#dxb').disabled=c?O.indexOf(c)>=O.length-1:DXS.p>=der();
    const ici=new Set((c?[c]:L.slice(DXS.p*2*K,DXS.p*2*K+2*K)).map(x=>nm(x)[0]));ABC.innerHTML=[...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'].map(l=>`<button data-l="${l}" class="${ici.has(l)?'on':''}" ${L.some(x=>nm(x)[0]===l)?'':'disabled'}>${l}</button>`).join('');
    ABC.querySelectorAll('button').forEach(b=>b.onclick=()=>{const p=Math.floor(L.findIndex(x=>nm(x)[0]===b.dataset.l)/K/2),s=c?-1:Math.sign(p-DXS.p);if(!s)return;DXS.c=null;DXS.p=p;tourne(s)});
    liv.querySelectorAll('.vg').forEach(b=>b.onclick=()=>{if(busy)return;DXS.c=b.dataset.c;tourne(1)});
    if(!c)return;const pl=liv.querySelector('[data-pl]');if(pl)pl.onclick=()=>pvPlein(pl,c,+pl.dataset.pl,nom(c,+pl.dataset.pl),nm(c),false);
    liv.querySelectorAll('.ct[data-j]').forEach(b=>b.onclick=()=>{const o=ND[+b.dataset.j];pvPlein(b,c,o.s,nom(c,o.s),dxL(c)[o.i].n,false)});
    liv.querySelectorAll('.gm').forEach(b=>b.onclick=()=>{const o=ND[+b.dataset.g];SFX.tap();evPlay({c,av:o.av,ap:o.s,el:o.el||'lumiere',x:0,p:EVP[o.k],k:EVP[o.k]===P3?'leg':'nor',re:()=>dexOpen()}).then(()=>{if($('ovBody').className.startsWith('escr'))dexOpen()})});
    liv.querySelectorAll('.hit').forEach(h=>{const g=liv.querySelector(`.gm[data-g="${h.dataset.h}"]`);h.onclick=()=>g.click();h.onpointerenter=()=>g.classList.add('vis');h.onpointerleave=()=>g.classList.remove('vis')});
    const cv=[...liv.querySelectorAll('.ins canvas')];if(cv.length)loadEvo().then(N=>cv.forEach(async k=>{const q=DEX[c].i[+k.dataset.i],[ap,av]=await Promise.all([N.charge(pUrl(c,q[0])),N.charge(pUrl(c,q[2]))]),t=document.createElement('canvas');t.width=640;t.height=360;N.abimee(t.getContext('2d'),ap,av,q[3],EVR[q[1]][2],1.65);k.getContext('2d').drawImage(t,155,10,330,330,0,0,180,180)}))};
  const pose=()=>{[PG.innerHTML,PD.innerHTML]=cont();lie()};
  const tourne=s=>{if(busy)return;const [g,d]=cont();if(ivReduced()){PG.innerHTML=g;PD.innerHTML=d;return lie()}busy=true;snd('flip'+(1+Math.floor(Math.random()*6)));
    const f=document.createElement('div');f.className='leaf '+(s>0?'av':'ar');f.innerHTML=s>0?`<div class="pag d">${PD.innerHTML}</div><div class="pag g dos">${g}</div>`:`<div class="pag g">${PG.innerHTML}</div><div class="pag d dos">${d}</div>`;liv.appendChild(f);if(s>0)PD.innerHTML=d;else PG.innerHTML=g;fit();
    const o=document.createElement('div');o.style.cssText='position:absolute;inset:0;pointer-events:none;z-index:2;background:linear-gradient(90deg,rgba(0,0,0,.45),transparent 30%,transparent 70%,rgba(0,0,0,.45))';liv.appendChild(o);o.animate([{opacity:0},{opacity:1},{opacity:0}],{duration:720});
    f.animate([{transform:'rotateY(0)'},{transform:`rotateY(${s>0?-180:180}deg)`}],{duration:720,easing:'cubic-bezier(.45,.05,.3,1)',fill:'both'}).onfinish=()=>{if(s>0)PG.innerHTML=g;else PD.innerHTML=d;f.remove();o.remove();busy=false;lie()}};
  const va=s=>{if(busy)return;if(DXS.c){const O=NOMS.filter(x=>!DXS.f||DEX[x]);const x=O[O.indexOf(DXS.c)+s];if(!x)return;DXS.c=x}else{const p=DXS.p+s;if(p<0||p>der())return;DXS.p=p}tourne(s)};
  st.querySelector('#dxa').onclick=()=>va(-1);st.querySelector('#dxb').onclick=()=>va(1);
  const maj=()=>{L=liste();DXS.p=0;DXS.c=null;pose()};
  st.querySelector('#dxq').oninput=v=>{DXS.q=v.target.value;maj()};st.querySelector('#dxf').onclick=v=>{DXS.f=!DXS.f;v.currentTarget.setAttribute('aria-pressed',DXS.f);SFX.tap();maj()};
  st.querySelector('#dxX').onclick=()=>{if(busy)return;if(DXS.c){const i=L.indexOf(DXS.c);DXS.c=null;if(i>=0)DXS.p=Math.floor(i/K/2);tourne(-1)}else{SFX.jclose&&SFX.jclose();$('ov').className='ov';pcCloseAll()}};
  if(c!==undefined)DXS.c=c;pose();document.fonts.ready.then(fit)}
window.dexOpen=dexOpen;
