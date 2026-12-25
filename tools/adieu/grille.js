/* défaite, version « enfermé » : la carte est dessinée DERRIÈRE la herse (repère de la scène 1344 x 756), les cendres passent entre les barreaux */
(()=>{let S=null;const R=Math.random,lerp=(a,b,u)=>a+(b-a)*u,sm=(a,b,q)=>{q=Math.max(0,Math.min(1,(q-a)/(b-a)));return q*q*(3-2*q)};
const T_HIT=1.2,T_HIT2=1.78,T_BURN=2.3,DUR=2.3,T_TXT=4.35,CW=226,CH=350,CX=672,CY=425,Q=1.5;
const IM=new Image;IM.src=window.__CARD;const LOG=n=>window.__log&&window.__log.push([n,window.__vtn()]);
const SPR={},spr=c=>SPR[c]||(SPR[c]=(()=>{const e=document.createElement('canvas');e.width=e.height=64;const y=e.getContext('2d'),g=y.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,`rgba(${c},1)`);g.addColorStop(.35,`rgba(${c},.45)`);g.addColorStop(1,`rgba(${c},0)`);y.fillStyle=g;y.fillRect(0,0,64,64);return e})());
const cvs=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
window.__AD=()=>{const B=document.getElementById('ovBody'),w=Math.round(CW*Q),h=Math.round(CH*Q),T=cvs(w,h);{const c=T.getContext('2d');c.filter='brightness(1.2) saturate(1.08)';c.drawImage(IM,0,0,w,h)}const D=cvs(w,h),d=D.getContext('2d');d.drawImage(T,0,0);d.globalCompositeOperation='source-in';d.fillStyle='#120b08';d.fillRect(0,0,w,h);
  const cv=cvs(1344*Q,756*Q);cv.className='rcC';B.querySelector('.rcS').appendChild(cv);const dk=document.createElement('div');dk.className='addk';B.appendChild(dk);
  S={B,T,D,w,h,cv,y:cv.getContext('2d'),dk,back:[],front:[],lq:0,O:cvs(w,h)};burnInit()};
function burnInit(){const {w,h}=S,n=w*h;S.px=S.T.getContext('2d').getImageData(0,0,w,h).data;S.I=S.O.getContext('2d').createImageData(w,h);const G=[];for(let i=0;i<4;i++){const a=new Float32Array(4225);for(let j=0;j<4225;j++)a[j]=R();G.push(a)}
  const no=(g,X,Y)=>{const i=X|0,j=Y|0,u=X-i,v=Y-j,a=u*u*(3-2*u),b=v*v*(3-2*v),f=(p,q)=>g[(q&63)*65+(p&63)];return lerp(lerp(f(i,j),f(i+1,j),a),lerp(f(i,j+1),f(i+1,j+1),a),b)};
  const H=S.th=new Float32Array(n);let lo=9,hi=-9;for(let y=0;y<h;y++)for(let X=0;X<w;X++){const u=X/w,v=y/h,z=no(G[0],u*4,v*6)*.5+no(G[1],u*10,v*15)*.27+no(G[2],u*26,v*40)*.15+no(G[3],u*60,v*62)*.08,t=(1-u)*.3-v*.7+.7+z*.95;H[y*w+X]=t;if(t<lo)lo=t;if(t>hi)hi=t}for(let i=0;i<n;i++)H[i]=(H[i]-lo)/(hi-lo);
  const o=[];for(let i=0;i<n;i++)if(S.px[i*4+3]>120)o.push(i);S.ord=o.sort((a,b)=>H[a]-H[b]);S.oi=0;S.p=-.1}
/* position : il arrive du fond en courant, percute la herse, recule, recommence, puis s'affaisse */
function pose(q){const a=sm(.12,1.12,q),run=Math.abs(Math.sin(q*15))*(1-a)*12;let z=lerp(.36,1,Math.pow(a,1.5)),y=lerp(500,CY,Math.pow(a,1.4))-run,x=CX+Math.sin(q*7.5)*7*(1-a),r=Math.sin(q*15)*.035*(1-a);
  for(const [t,f] of [[T_HIT,1],[T_HIT2,.85]]){const d=q-t;if(d>0&&d<.55){z-=.085*f*Math.sin(Math.min(1,d/.42)*Math.PI);r+=Math.sin(d*26)*.022*Math.exp(-d*7)*f}}
  const e=sm(T_BURN-.15,T_BURN+.6,q);y+=7*e;r+=.03*e;return{x,y,z,r,far:1-a}}
const step=(P,dt,t)=>{for(let i=P.length;i--;){const p=P[i];p.l+=dt/p.m;if(p.l>=1){P.splice(i,1);continue}p.vx+=(p.ax||0)*dt;p.vy+=(p.g||0)*dt;p.x+=(p.vx+Math.sin(t*2.1+p.y*.012+p.p)*(p.w||0))*dt;p.y+=(p.vy+Math.cos(t*1.7+p.x*.011+p.p)*(p.w||0)*.6)*dt}};
const draw=(x,P,t)=>{for(const p of P){const l=p.l;if(p.k===0){const al=Math.sin(Math.min(1,l*6)*1.57)*(1-l)*(.7+.3*Math.sin(t*11+p.p)),r=p.s*3.2,v=p.s*1.1;x.globalCompositeOperation='lighter';x.globalAlpha=al*.55;x.drawImage(spr('255,140,50'),p.x-r,p.y-r,r*2,r*2);x.globalAlpha=al;x.drawImage(spr('255,232,180'),p.x-v,p.y-v,v*2,v*2)}
  else if(p.k===1){const h=Math.min(1,l*2.6),z=p.s*(1-l*.5),g=78+44*p.b,c=(a,b)=>Math.round(lerp(a,b,h));x.globalCompositeOperation='source-over';x.globalAlpha=Math.min(1,(1-l)*1.7);x.fillStyle=`rgb(${c(Math.min(255,p.c[0]*.7+110),g)},${c(p.c[1]*.8+40,g*.96)},${c(p.c[2]*.8,g*.93)})`;x.save();x.translate(p.x,p.y);x.rotate(p.p+l*p.r);x.fillRect(-z/2,-z*.32,z,z*.64);x.restore()}
  else{const r=p.s*(1+l*2);x.globalCompositeOperation='source-over';x.globalAlpha=.2*(1-l)*Math.min(1,l*7);x.drawImage(spr('178,160,136'),p.x-r,p.y-r*.6,r*2,r*1.2)}}x.globalAlpha=1;x.globalCompositeOperation='source-over'};
const clang=(n,f)=>{for(let i=0;i<n;i++){const a=R()*6.283,v=60+R()*260;S.front.push({k:0,x:CX+(Math.floor(R()*5)-2)*51+R()*8,y:330+R()*200,vx:Math.cos(a)*v,vy:Math.sin(a)*v-70,g:620,l:0,m:.3+R()*.5,s:.8+R()*1.3,p:R()*9})}for(let i=0;i<n/3;i++)S.front.push({k:2,x:540+R()*264,y:560+R()*60,vx:(R()-.5)*60,vy:10+R()*20,l:0,m:.8+R()*.6,s:14+R()*16,p:0})};
window.__ADh=(x,q)=>{if(!S)return;const dt=Math.max(0,Math.min(.05,q-S.lq));S.lq=q;S.q=q;const o=pose(q),t=q;
  S.dk.style.opacity=sm(.3,1.6,q);{const z=1+.42*sm(.1,1.15,q)+.05*sm(1.2,4.4,q)-.22*sm(T_TXT-.3,T_TXT+1.6,q);S.az=S.az||S.B.querySelector('.arz');S.az.style.transition='none';S.az.style.transform=`translateY(${(-1.5*(z-1)/.42).toFixed(2)}%) scale(${z.toFixed(4)})`}let hx=0;for(const [T0,f] of [[T_HIT,1],[T_HIT2,.8]]){const d=q-T0;if(d>0&&d<.6)hx+=Math.sin(d*88)*4.2*f*Math.exp(-d*8)}window.__HXo=hx;
  if(q>=T_HIT&&!S.h1){S.h1=1;LOG('ad-g1');clang(34)}if(q>=T_HIT2&&!S.h2){S.h2=1;LOG('ad-g2');clang(26)}if(q>=T_BURN&&!S.h3){S.h3=1;LOG('ad-d')}
  const p=S.p=q<T_BURN?-.12:-.1+1.13*Math.pow(Math.min(1,(q-T_BURN)/DUR),.86);step(S.back,dt,t);
  /* halo derrière lui, puis la carte */
  x.save();const lum=.5*(1-sm(1.2,2.2,q))+.34*(1-sm(.4,1,p));x.globalAlpha=lum*sm(0,.4,q);x.globalCompositeOperation='lighter';x.drawImage(spr('255,196,120'),o.x-CW*o.z*1.25,o.y-CH*o.z*.95,CW*o.z*2.5,CH*o.z*1.9);x.restore();
  if(p<1.02){x.save();x.globalAlpha=sm(.08,.3,q);x.translate(o.x,o.y);x.rotate(o.r);x.scale(o.z/Q,o.z/Q);const w=S.w,h=S.h;
    if(q<T_BURN){x.drawImage(S.T,-w/2,-h/2);const f=Math.min(.86,o.far*1.25);if(f>.01){x.globalAlpha*=f;x.drawImage(S.D,-w/2,-h/2)}}
    else{burn(p,o);x.drawImage(S.O,-w/2,-h/2)}x.restore()}
  draw(x,S.back,t);
  /* devant la herse */
  const y=S.y;y.setTransform(1,0,0,1,0,0);y.clearRect(0,0,S.cv.width,S.cv.height);y.setTransform(Q,0,0,Q,0,0);step(S.front,dt,t);draw(y,S.front,t);
  if(q>T_TXT&&!S.txt){S.txt=1;const d=document.createElement('div');d.className='adt';d.innerHTML=window.__TXT;S.B.appendChild(d);const b=document.createElement('div');b.className='adb arR';b.innerHTML='<button class="top1">Continuer</button>';S.B.appendChild(b);LOG('lose')}};
/* lueur du feu, cachée par les barreaux */
window.__ADl=(g,dot)=>{if(!S||S.p<0||S.p>1.1)return;const a=Math.sin(Math.min(1,Math.max(0,S.p))*Math.PI),y=CY+CH*(.45-.85*S.p);dot('255,130,50',CX,y,210,170,a*.36);dot('255,190,110',CX,y,120,90,a*.22)};
function burn(p,o){const D=S.px,I=S.I.data,T=S.th,w=S.w,h=S.h,n=w*h;for(let i=0;i<n;i++){const e=T[i]-p,k=i*4;if(e<0){I[k+3]=0;continue}let r=D[k],g=D[k+1],b=D[k+2];if(e<.13){const c=1-(e-.032)/.098,z=e<.032?1:c*c*.85;r*=1-z*.85;g*=1-z*.88;b*=1-z*.88;if(e<.032){const f=1-e/.032;r=255;g=95+f*145;b=24+f*120}else if(e<.056){const f=1-(e-.032)/.024;r+=215*f;g+=62*f;b+=8*f}}I[k]=r;I[k+1]=g;I[k+2]=b;I[k+3]=D[k+3]}S.O.getContext('2d').putImageData(S.I,0,0);
  const A=S.ord;for(;S.oi<A.length&&T[A[S.oi]]<p;S.oi++){if(S.oi%30)continue;const i=A[S.oi],x=o.x+((i%w)/w-.5)*CW*o.z,y=o.y+(((i/w)|0)/h-.5)*CH*o.z,fire=R()<.16,fr=R()<.6;(fr?S.front:S.back).push({k:fire?0:1,c:[D[i*4],D[i*4+1],D[i*4+2]],b:R(),r:(R()-.5)*12,x,y,vx:(R()-.35)*50,vy:-12-R()*46,ax:(fr?95:40)+R()*(fr?170:60),g:-26-R()*62,w:40,l:0,m:1+R()*1.6,s:(fire?1.2+R()*1.6:1.4+R()*2.5)*(fr?1.15:.85),p:R()*9})}}
const st=document.createElement('style');st.textContent=`.addk{position:absolute;inset:0;z-index:3;opacity:0;pointer-events:none;background:radial-gradient(ellipse 62% 80% at 50% 50%,transparent 28%,rgba(5,7,14,.72) 85%)}
.adt{position:absolute;left:0;right:0;top:47%;transform:translateY(-50%);z-index:5;text-align:center;animation:adt .9s both}.adt::before{content:"";position:absolute;left:20%;right:20%;top:-60%;bottom:-60%;z-index:-1;background:radial-gradient(ellipse,rgba(5,7,14,.8),transparent 68%)}.adt h2{margin:0;font:700 calc(64*var(--b))/1.1 Cinzel,serif;color:#F3EAD6;text-shadow:0 2px 8px #000,0 0 40px #000}
.adt p{margin:calc(12*var(--b)) 0 0;font:600 calc(22*var(--b))/1.3 Inter,sans-serif;color:#E0D7C2;text-shadow:0 1px 6px #000,0 0 18px #000}@keyframes adt{from{opacity:0;filter:blur(8px)}}
.adb{position:absolute!important;z-index:5;left:calc(70*var(--b));right:calc(70*var(--b));bottom:calc(24*var(--b));margin:0!important;animation:adt .7s .5s both}`;document.head.appendChild(st)})()
