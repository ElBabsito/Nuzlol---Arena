/* MAQUETTE (26/12), pas dans le jeu : parcours d'un champion (skins obtenus, actuel, suite cachée) ; Légende = arbre entier, consultation seule */
const PVI=pnSv('<path d="M12 21v-7M12 14C12 9 5 11 5 6M12 14c0-5 7-3 7-8M12 14V6"/><circle cx="5" cy="4" r="1.6"/><circle cx="12" cy="4" r="1.6"/><circle cx="19" cy="4" r="1.6"/>');
/* rang pas encore atteint : la bulle ne promet que ce qui est sûr, l'évolution à 5 ou 7 reste une surprise */
{const p0=pnRew;pnRew=(c,i)=>cwins(c)>=PNR[i][0]?p0(c,i):i===3?'Build à volonté':i===4?'Cadre légendaire':p0(c,i)}
{const t0=pnTop;pnTop=c=>t0(c)+`<button class="pnE" id="pnE" aria-label="Voir les évolutions de ${esc(dn(c))}">${PVI}Évolutions</button>`}
async function evVoir(c,re){/* re = retour d'une animation : pas de nouvelle ouverture animée ; re.j = skin regardé */
  const L=await loadLin(),r=S.run,l=(r.lin||{})[c],w=cwins(c),leg=w>=P3;await loadSkins();
  const st=evScr(),e=v=>`calc(${v}*var(--e))`,box=(x,y,W,H)=>`left:${e(x)};top:${e(y)};width:${e(W)};height:${e(H)}`;
  const fr=(W,H,z,k)=>pnFrame(W,H,z,k).replace(/<path fill="url\(#pnfleg\)"[^>]*\/>/,''),nom=n=>evCourt(c,n)||'Classique';
  const X=`<button class="fx" id="pvX" aria-label="Fermer">${pnSv('<path d="M6 6l12 12M18 6L6 18"/>')}</button>`;
  /* skin de départ : celui de la première game (0, ou le skin choisi d'un shiny) */
  const g=[...r.log].reverse().find(z=>z.c===c&&'sk' in z),b0=g&&!(l&&l.s.includes(g.sk|0))?g.sk|0:0;
  const gem=(x,y,z,g,cl,n,d)=>`<button class="gm ${cl}" data-g="${g}" aria-label="Revoir l'évolution : ${esc(n)}" title="Voir l'évolution" style="--d:${d}s;${box(x-z/2,y-z/2,z,z)}"><svg viewBox="0 0 100 100" aria-hidden="true"><path d="M50 3L97 50 50 97 3 50z" fill="#120C04"/><path d="M50 10L90 50 50 90 10 50z" fill="url(#pvG)" stroke="#FBEDBE" stroke-width="2"/><path d="M42 33l24 17-24 17z" fill="#2A1C05"/></svg></button>`;
  const DG='<defs><linearGradient id="pvG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FBEDBE"/><stop offset=".5" stop-color="#D5AF55"/><stop offset="1" stop-color="#8A6628"/></linearGradient></defs>';
  /* rejoue l'évolution telle qu'elle s'est passée (instable comprise), puis revient ici */
  const rejoue=async(av,ap,k,moi,j,el)=>{const u=moi&&uxOf(c,ap),p=EVP[k],E=u?u[2]:moi?l.e[k]:el;SFX.tap();
    await evPlay({c,av,ap,el:E||'lumiere',x:u?u[0]:0,p,k:p===P3?'leg':u?'ins':shyOf(c)&&moi?'shy':'nor',re:()=>evVoir(c,{j})});if($('ovBody').className.startsWith('escr'))evVoir(c,{j})};
  if(!leg){
    const G=[{n:b0,i:0}];EVP.forEach((v,k)=>{if(l&&w>=v&&l.s[k]>=0)G.push({n:l.s[k],i:k+2,k})});G.push({n:-1});/* toujours une seule carte cachée : on ne sait pas combien il en reste */
    const N=G.length,W=358,H=560,pas=N>3?452:N>2?520:600,x0=960-(N-1)*pas/2,cur=G.reduce((a,z,k)=>z.n>=0?k:a,0),P=G.map((z,k)=>[x0+k*pas,322-k*(108/(N-1))]);
    const seg=k=>{const [a,b]=[P[k],P[k+1]],y0=a[1]+H/2,y1=b[1]+H/2;return `M${a[0]+W/2-6} ${y0}C${a[0]+pas/2} ${y0} ${b[0]-pas/2} ${y1} ${b[0]-W/2+6} ${y1}`};
    st.innerHTML=`<div class="pv par${re?' calme':''}"><div class="bg"></div><div class="bs" style="background-image:url('${pUrl(c,G[cur].n)}')"></div><svg class="th" viewBox="0 0 1920 1080">${DG}${P.slice(1).map((_,k)=>`<path class="o" d="${seg(k)}"/><path class="${k<cur?'g':'d'}"${k<cur?' pathLength="100"':''} style="--d:${.7+k*.95}s" d="${seg(k)}"/>${k<cur?`<path class="hit" data-h="${k+1}" d="${seg(k)}"/>`:''}`).join('')}</svg>
    <h2 class="tn" style="left:0;right:0;top:${e(34)}"><span>${esc(dn(c))}</span></h2>${l&&!l.d?`<p class="sl" style="left:0;right:0;top:${e(124)}">${esc(l.n)}</p>`:''}
    ${G.map((z,k)=>{const [x,y]=P[k],h=z.n<0,ux=!h&&uxOf(c,z.n),T=h?'div':'button';return `<${T} class="ct ${h?'hid':'nm'}${k===cur?' pvc':''}" ${h?'':`data-v="${k}" aria-label="${esc(nom(z.n))}, voir en grand"`} style="--d:${.25+k*.95}s;${box(x-W/2,y,W,H)}"><span><i style="background-image:${h?'url(img/dos-inconnu.webp)':vtBg(c,z.n).replace(/"/g,"'")}"></i>${fr(W,H,.8,h?'or':k===cur&&shyOf(c)?'shy':'or')}</span>${h?'':`<div class="no">${esc(nom(z.n))}</div>`}</${T}>${h?'':`<div class="rg" style="--d:${.6+k*.95}s;left:${e(x-W/2)};width:${e(W)};top:${e(y+H+18)}">${PNR[z.i][1]}${ux?'<small class="pvr">Évolution instable</small>':''}</div>`}`}).join('')}
    ${G.map((z,k)=>!k||z.n<0?'':gem((P[k-1][0]+P[k][0])/2,(P[k-1][1]+P[k][1]+H)/2,54,k,'mi',nom(z.n),.1+k*.95)).join('')}${X}</div>`;
    st.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{const z=G[+b.dataset.v];pvPlein(b,c,z.n,nom(z.n),PNR[z.i][1])});
    st.querySelectorAll('.gm').forEach(b=>b.onclick=()=>{const k=+b.dataset.g,z=G[k];rejoue(G[k-1].n,z.n,z.k,true)});
  }else{
    const A=L[c].l,n=A.length,mi=Math.max(0,A.findIndex(z=>l&&z.n===l.n)),PX=n===4?315:n===3?380:440,cx=1235,W=146,H=228,RY=[664,402,140],col=i=>cx+(i-(n-1)/2)*PX;
    const nd=[],ar=[],key={};
    A.forEach((z,i)=>{let av=null;[0,1,2].forEach(k=>{if(z.s[k]<0)return;let x=col(i),me=i===mi;
      if(k===0&&z.c){const gr=A.map((q,j)=>j).filter(j=>A[j].c&&A[j].s[0]===z.s[0]);if(gr.length>1){x=gr.reduce((a,j)=>a+col(j),0)/gr.length;me=gr.includes(mi);if(key[z.s[0]]){av=key[z.s[0]];return}}}
      const V=z.b&&z.b[0]===k?[[z.s[k],-80],[z.b[1],80]]:[[z.s[k],0]],pr=me?l.s[k]:null;let nx=null;
      V.forEach(([s,dx])=>{const o={s,k,i,x:x+dx,y:RY[k],me:me&&(V.length<2||s===pr),av:av?av.s:b0,el:dx>0?z.b[2]:z.e[k]};nd.push(o);ar.push([av||{x:cx,y:930,r:1},o]);if(!nx||o.me)nx=o});
      if(V.length>1&&!nx.me)nx={...nx,x};if(k===0&&z.c)key[z.s[0]]=nx;av=nx})});
    const top=A.map((z,i)=>Math.min(...nd.filter(o=>o.i===i).map(o=>o.y))),mine=nd.filter(o=>o.me),last=mine[mine.length-1];
    const pth=([a,b])=>{const y0=a.r?a.y:a.y+8,y1=b.y+H-6;return Math.abs(a.x-b.x)<2?`M${a.x} ${y0}V${y1}`:`M${a.x} ${y0}C${a.x} ${(y0+y1)/2-(a.r?18:0)} ${b.x} ${(y0+y1)/2+(a.r?18:0)} ${b.x} ${y1}`};
    const T1=1.15+last.k*.85,AU=T1+.75;/* T1 = sa grande carte s'allume ; AU = les autres lignées arrivent */
    const sty=k=>k?'<path class="g" ':'<path class="q" ';
    st.innerHTML=`<div class="pv arb${re?' calme':''}"><div class="bg"></div><div class="bs"></div><svg class="th" viewBox="0 0 1920 1080">${DG}${ar.slice().sort((a,b)=>a[1].me-b[1].me).map(q=>`<g style="--d:${q[1].me?.35+q[1].k*.85:AU+q[1].k*.35}s"><path class="o" d="${pth(q)}"/>${q[1].me?`<path class="q" d="${pth(q)}"/>`:''}${sty(q[1].me)}pathLength="100" d="${pth(q)}"/><path class="hit" data-h="${nd.indexOf(q[1])}" d="${pth(q)}"/></g>`).join('')}</svg>
    <h2 class="tn" style="left:${e(50)};width:${e(500)};top:${e(48)};font-size:${e(62)}"><span>${esc(dn(c))}</span></h2>
    <button class="ct pvB" aria-label="Voir en grand" style="--d:${T1}s;${box(80,154,440,688)}"></button><p class="sl" id="pvN" style="--d:${T1+.15}s;left:${e(30)};width:${e(540)};top:${e(890)}"></p>
    ${A.map((z,i)=>`<div class="he${i===mi?' mi':''}" style="--d:${i===mi?T1-.2:AU+1}s;left:${e(col(i)-PX/2)};width:${e(PX)};top:${e(top[i]-42)}">${esc(z.n.replace(/^Lignée\s+/,''))}</div>`).join('')}
    ${nd.map((o,j)=>`<button class="ct ${o.me?'mi':'au'}" data-j="${j}" aria-label="${esc(nom(o.s))}" style="--d:${o.me?.85+o.k*.85:AU+.15+o.k*.35}s;${box(o.x-W/2,o.y,W,H)}"><span><i style="background-image:${(o.me?vtBg(c,o.s):`url('${pUrl(c,o.s)}')`).replace(/"/g,"'")}"></i>${fr(W,H,.42,o===last?'leg':'or')}</span></button>`).join('')}
    ${nd.map((o,j)=>gem(o.x,o.y+H+17,o.me?44:32,j,o.me?'mi':'au',nom(o.s),o.me?.75+o.k*.85:AU+.35+o.k*.35)).join('')}
    ${[3,5,7].map((v,k)=>`<div class="hx7" style="--d:${.95+k*.85}s;left:${e(1858)};top:${e(RY[k]+H/2)}"><svg viewBox="0 0 100 100"><path d="M50 3l40.7 23.5v47L50 97 9.3 73.500v-47z" fill="#D5AF55" stroke="#FBEDBE" stroke-width="3"/></svg><b>${v}</b></div>`).join('')}
    <span class="ra" style="${box(cx-56,928,112,112)};background-image:url('${pUrl(c,b0)}')"></span>${X}</div>`;
    const voir=j=>{const o=nd[j],B=st.querySelector('.pvB');st.querySelectorAll('.ct[data-j]').forEach(b=>b.classList.toggle('on',+b.dataset.j===j));
      B.innerHTML=`<span><i style="background-image:${(o.me?vtBg(c,o.s):`url('${pUrl(c,o.s)}')`).replace(/"/g,"'")}"></i>${fr(440,688,.95,o===last?'leg':'or')}</span>${o===last?'<img class="pi" alt="" src="img/renc/legende-pierre.webp">':''}`;
      st.querySelector('.bs').style.backgroundImage=`url('${pUrl(c,o.s)}')`;$('pvN').innerHTML=`<b style="color:var(--gold2);font-size:1.15em">${esc(nom(o.s))}</b><br>${esc(A[o.i].n)}`};
    let vu=-1,doigt=false;const plein=(j,b)=>{const o=nd[j];pvPlein(b,c,o.s,nom(o.s),A[o.i].n,o.me)},va=j=>{vu=j;voir(j)};
    /* souris : survol = à gauche, clic = plein écran ; doigt : 1er appui = à gauche, 2e = plein écran */
    st.querySelectorAll('.ct[data-j]').forEach(b=>{const j=+b.dataset.j;b.onpointerenter=v=>v.pointerType==='mouse'&&va(j);b.onpointerdown=v=>{doigt=v.pointerType!=='mouse'};b.onclick=()=>{if(doigt&&vu!==j){SFX.tap();return va(j)}va(j);plein(j,b)}});
    st.querySelector('.pvB').onclick=v=>plein(vu,v.currentTarget);st.querySelectorAll('.gm').forEach(b=>b.onclick=()=>{const j=+b.dataset.g,o=nd[j];rejoue(o.av,o.s,o.k,o.me,j,o.el)});
    va(re&&re.j>=0?re.j:nd.indexOf(last));window.__pv=va;
  }
  /* noms ajustés à la place disponible */
  const fit=()=>{const f=(t,W)=>{let z=100;t.style.fontSize='';const b=parseFloat(getComputedStyle(t).fontSize);while(t.scrollWidth>W()&&z>50)t.style.fontSize=b*(z-=4)/100+'px'};const h=st.querySelector('h2>span');h.style.whiteSpace='nowrap';h.style.flex='none';f(h,()=>h.parentNode.clientWidth*(leg?.8:.6));st.querySelectorAll('.he').forEach(t=>f(t,()=>t.clientWidth))};fit();document.fonts.ready.then(fit);
  /* le fil lui-même se clique, comme son losange */
  st.querySelectorAll('.hit').forEach(h=>{const g=st.querySelector(`.gm[data-g="${h.dataset.h}"]`);if(!g)return;h.onclick=()=>g.click();h.onpointerenter=()=>g.classList.add('vis');h.onpointerleave=()=>g.classList.remove('vis')});
  /* un clic pendant l'ouverture la termine */
  st.firstChild.addEventListener('pointerdown',()=>st.firstChild.classList.add('calme'),{once:true});
  $('pvX').onclick=()=>{SFX.tap();$('ov').className='ov';openPano(c)};
}
/* une illustration en plein écran, qui part de la carte touchée ; un clic n'importe où (ou Échap) la referme.
   PVZ = 'A' elle s'agrandit, 'B' elle se retourne en s'agrandissant, 'C' un rideau d'or s'ouvre. Mouvement réduit : simple fondu */
let PVZ=window.__pvz||'A',PVF=0;
function pvPlein(b,c,n,t,s,moi=true){const st=$('ovBody'),u=moi?pSrc(c,n):pUrl(c,n),d=document.createElement('button'),M=window.__pvz||PVZ,rm=ivReduced();d.className='pvz';d.setAttribute('aria-label','Fermer l\u2019image');
  const son=()=>{let k;do k=1+Math.floor(Math.random()*6);while(k===PVF);PVF=k;snd('flip'+k)},bg=`background-image:url('${u}')`;
  d.innerHTML=`<i class="fd"></i><i class="fl" style="${bg}"></i><i class="im" style="${bg}"></i><span class="bx"><i style="${bg}"></i><i class="ds"></i></span><i class="ri"></i><i class="ri"></i><span class="lg"><b class="tn"><span>${esc(t)}</span></b><em>${esc(s)}</em></span>`;st.appendChild(d);d.focus({preventScroll:true});
  const [fd,fl,im,bx,r1,r2,lg]=d.children,B=st.getBoundingClientRect(),q=(b.querySelector('span>i')||b).getBoundingClientRect(),z=im.getBoundingClientRect(),px=(l,t,w,h)=>({left:l-B.left+'px',top:t-B.top+'px',width:w+'px',height:h+'px'});
  const an=(e,k,ms,delay=0,easing='cubic-bezier(.3,.75,.2,1)')=>e.animate(k,{duration:rm?1:ms,delay:rm?0:delay,easing,fill:'both'}),op=(e,a,z,ms,dl)=>an(e,[{opacity:a},{opacity:z}],ms,dl,'ease-out');
  const D={A:340,B:560,C:460}[M],de=px(q.left,q.top,q.width,q.height),a=px(z.left,z.top,z.width,z.height),carte=b.querySelector(':scope>span');
  if(rm){bx.remove();op(d,0,1,180)}else if(M==='C'){bx.remove();const cx=(q.left+q.width/2-B.left)/B.width*100;
    op(fd,0,1,D);const cl=(l,r)=>`inset(0 ${100-r}% 0 ${l}%)`;d.style.setProperty('--cx',cx+'%');for(const e of [fl])an(e,[{clipPath:cl(cx,cx)},{clipPath:cl(0,100)}],D);
    const zl=(cx/100*B.width+B.left-z.left)/z.width*100;an(im,[{clipPath:cl(zl,zl),filter:'brightness(1.7)'},{clipPath:cl(0,100),filter:'none'}],D);
[[r1,'0%'],[r2,'100%']].forEach(([e,x])=>{an(e,[{left:cx+'%'},{left:x}],D);op(e,1,0,140,D-60)})}
  else{carte&&(carte.style.visibility='hidden');op(fd,0,1,D);op(fl,0,1,120,D-60);op(im,0,1,90,D-20);
    an(bx,[{...de,filter:'brightness(1.35)'},{...a,filter:'none'}],D);an(bx.firstChild,[{backgroundPosition:'50% 20%'},{backgroundPosition:'50% 50%'}],D);op(bx,1,0,160,D+70);
    if(M==='B'){bx.classList.add('tr');[...bx.children].forEach((e,i)=>an(e,[{transform:`rotateY(${i?180:0}deg)`,...(i?{}:{backgroundPosition:'50% 20%'})},{transform:`rotateY(${i?540:360}deg)`,...(i?{}:{backgroundPosition:'50% 50%'})}],D,0,'cubic-bezier(.4,.2,.25,1)'))}}
  an(lg,[{opacity:0,transform:'translateY(18px)'},{opacity:1,transform:'none'}],260,D-80);son();
  let clos=false;const off=e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();fin()}},fin=()=>{if(clos)return;clos=true;removeEventListener('keydown',off,true);const E=()=>{if(carte)carte.style.visibility='';d.remove()};SFX.card();op(lg,1,0,90);
    if(rm||M==='C'){op(d,1,0,rm?1:200);return void setTimeout(E,rm?20:210)}
    op(im,1,0,60);op(fl,1,0,140);op(fd,1,0,240);op(bx,1,1,1);bx.classList.remove('tr');bx.lastChild.style.display='none';an(bx,[a,de],250);an(bx.firstChild,[{backgroundPosition:'50% 50%'},{backgroundPosition:'50% 20%'}],250);setTimeout(E,255)};
  addEventListener('keydown',off,true);d.onclick=fin}
document.addEventListener('click',v=>{const b=v.target.closest&&v.target.closest('#pnE');if(b){SFX.tap();pnShut();evVoir(PNC)}});
