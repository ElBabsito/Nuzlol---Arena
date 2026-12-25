(()=>{let S=null;const sm=(a,b,q)=>{q=Math.max(0,Math.min(1,(q-a)/(b-a)));return q*q*(3-2*q)},R=Math.random,lerp=(a,b,u)=>a+(b-a)*u;
const IM=new Image;IM.src=window.__CARD;
const SPR={},spr=c=>SPR[c]||(SPR[c]=(()=>{const e=document.createElement('canvas');e.width=e.height=64;const y=e.getContext('2d'),g=y.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,`rgba(${c},1)`);g.addColorStop(.35,`rgba(${c},.45)`);g.addColorStop(1,`rgba(${c},0)`);y.fillStyle=g;y.fillRect(0,0,64,64);return e})());
const cvs=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const LOG=n=>window.__log&&window.__log.push([n,window.__vtn()]);
window.__ADp=B=>{const h=B.querySelector('.st.on .sth');if(!h)return;const z=h.getBoundingClientRect(),W=innerWidth,H=innerHeight;h.style.visibility='hidden';
  const cv=cvs(W,H);cv.className='adc';cv.style.cssText='position:absolute;inset:0;width:100%;height:100%;z-index:4;pointer-events:none';B.appendChild(cv);
  const dk=document.createElement('div');dk.className='addk';B.insertBefore(dk,cv);
  const ch=Math.round(H*.5),cw=Math.round(ch*300/464);
  S={B,cv,x:cv.getContext('2d'),W,H,cw,ch,fx:z.left+z.width/2,fy:z.top+z.height/2,fs:z.height/ch,tx:W/2,ty:H*.455,t0:-1,imp:1e9,P:[],V:window.__V,last:0,floor:H*.845,dk};
  const T=cvs(cw,ch);T.getContext('2d').drawImage(IM,0,0,cw,ch);S.T=T;({A:iniA,B:iniB,C:iniC})[S.V]();requestAnimationFrame(loop)};
window.__AD=()=>{S.end=1};
function loop(t){if(!S||!S.cv.isConnected)return;if(S.t0<0)S.t0=S.last=t;const dt=Math.min(.05,(t-S.last)/1000);S.last=t;if(S.end===1){S.end=2;S.imp=t+1150}
  const x=S.x,a=(t-S.t0)/1000,q=(t-S.imp)/1000;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.globalCompositeOperation='source-over';x.clearRect(0,0,S.W,S.H);
  const u=sm(0,.62,a);let X=lerp(S.fx,S.tx,u),Y=lerp(S.fy,S.ty,u)-Math.sin(u*Math.PI)*S.H*.05+Math.sin(a*1.6)*S.H*.004*u,Z=lerp(S.fs,1,u);
  S.dk.style.opacity=u*.75+.25*sm(0,.6,q);
  if(q>0&&q<.5){X+=Math.sin(q*75)*S.H*.009*Math.exp(-q*8);Y+=Math.cos(q*88)*S.H*.012*Math.exp(-q*8)}
  ({A:drA,B:drB,C:drC})[S.V](x,q,dt,X,Y,Z);parts(x,dt,t/1000);
  const te={A:1.7,B:1.75,C:2.6}[S.V];if(q>te&&!S.txt){S.txt=1;const d=document.createElement('div');d.className='adt '+(S.V==='A'?'low':'');d.innerHTML=window.__TXT;S.B.appendChild(d);const b=document.createElement('div');b.className='adb arR';b.innerHTML='<button class="top1">Continuer</button>';S.B.appendChild(b);LOG('lose')}
  requestAnimationFrame(loop)}
const shadow=(x,X,Y,Z,al,gold)=>{x.save();x.globalAlpha=al;x.drawImage(spr('0,0,0'),X-S.cw*Z*1.05,Y-S.ch*Z*.85,S.cw*Z*2.1,S.ch*Z*1.8);if(gold>0){x.globalCompositeOperation='lighter';x.globalAlpha=gold;x.drawImage(spr('255,190,90'),X-S.cw*Z*1.15,Y-S.ch*Z*.95,S.cw*Z*2.3,S.ch*Z*1.9)}x.restore()};
const put=(x,im,X,Y,Z,r)=>{x.save();x.translate(X,Y);r&&x.rotate(r);x.scale(Z,Z);x.drawImage(im,-S.cw/2,-S.ch/2);x.restore()};
function parts(x,dt,t){const P=S.P,s=S.H/900;for(let i=P.length;i--;){const p=P[i];p.l+=dt/p.m;if(p.l>=1){P.splice(i,1);continue}
  if(p.l<0)continue;
  p.vx+=(p.ax||0)*dt;p.vy+=(p.g||0)*dt;p.x+=(p.vx+Math.sin(t*2.1+p.y*.012+p.p)*(p.w||0))*s*dt;p.y+=(p.vy+Math.cos(t*1.7+p.x*.011+p.p)*(p.w||0)*.6)*s*dt;
  if(p.k===0){/* braise */const al=Math.sin(Math.min(1,p.l*6)*1.57)*(1-p.l)*(.7+.3*Math.sin(t*11+p.p));x.globalCompositeOperation='lighter';x.globalAlpha=al*.55;const r=p.s*3.2*s;x.drawImage(spr('255,140,50'),p.x-r,p.y-r,r*2,r*2);x.globalAlpha=al;const v=p.s*1.1*s;x.drawImage(spr('255,232,180'),p.x-v,p.y-v,v*2,v*2)}
  else if(p.k===1){/* éclat de la carte */const h=Math.min(1,p.l*2.6),z=p.s*s*(1-p.l*.55),g=70+40*p.b;x.globalCompositeOperation='source-over';x.globalAlpha=Math.min(1,(1-p.l)*1.7);const c=(a,b)=>Math.round(lerp(a,b,h));x.fillStyle=`rgb(${c(Math.min(255,p.c[0]*.7+110),g)},${c(p.c[1]*.8+40,g*.96)},${c(p.c[2]*.8,g*.93)})`;x.save();x.translate(p.x,p.y);x.rotate(p.p+p.l*p.r);x.fillRect(-z/2,-z*.32,z,z*.64);x.restore()}
  else{/* poussière */const r=p.s*s*(1+p.l*2);x.globalCompositeOperation='source-over';x.globalAlpha=.22*(1-p.l)*Math.min(1,p.l*7);x.drawImage(spr('178,160,136'),p.x-r,p.y-r*.6,r*2,r*1.2)}}
  x.globalAlpha=1;x.globalCompositeOperation='source-over'}
/* A : elle s'éteint */
function iniA(){const g=cvs(S.cw,S.ch),y=g.getContext('2d');y.filter='grayscale(1) brightness(.5) contrast(.92)';y.drawImage(S.T,0,0);S.G=g;S.O=cvs(S.cw,S.ch)}
function drA(x,q,dt,X,Y,Z){const u=sm(.15,1.75,q),r=-.055*sm(.5,1.9,q);Y+=S.H*.02*sm(.5,1.9,q);shadow(x,X,Y,Z,.75,.42*(1-u));if(q>.15&&!S.a0){S.a0=1;LOG('ad-a')}
  if(u<=0)return put(x,S.T,X,Y,Z,r);const o=S.O.getContext('2d'),h=S.ch,m=h*.2,l=-m+(h+m)*u;o.globalCompositeOperation='source-over';o.clearRect(0,0,S.cw,h);o.drawImage(S.T,0,0);o.globalCompositeOperation='destination-in';const g=o.createLinearGradient(0,l,0,l+m);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'#000');o.fillStyle=g;o.fillRect(0,0,S.cw,h);
  put(x,S.G,X,Y,Z,r);put(x,S.O,X,Y,Z,r);
  if(u<1)for(let i=0;i<9*dt*30;i++){const e=R(),yy=l+m*(.3+R()*.5);if(yy<0||yy>h)continue;const xx=e<.35?-S.cw/2+R()*10:e<.7?S.cw/2-R()*10:(R()-.5)*S.cw;S.P.push({k:R()<.55?0:1,c:[150,120,90],b:R(),r:4,x:X+xx,y:Y-h/2+yy,vx:(R()-.5)*30,vy:-20-R()*70,g:-12,w:22,l:0,m:1+R()*1.5,s:1.6+R()*2.4,p:R()*9})}
  else if(R()<dt*7)S.P.push({k:1,c:[90,80,70],b:R(),r:4,x:X+(R()-.5)*S.cw,y:Y+(R()-.5)*h,vx:(R()-.5)*20,vy:-14-R()*24,w:20,l:0,m:2.2,s:2+R()*2,p:R()*9})}
/* B : elle se brise */
function iniB(){const w=S.cw,h=S.ch,ix=w*.57,iy=h*.4,N=84,sd=[];for(let i=0;i<N;i++){for(let k=0;k<40;k++){const a=R()*6.283,d=Math.pow(R(),1.25)*h*.72,X=ix+Math.cos(a)*d*.85,Y=iy+Math.sin(a)*d;if(X>0&&X<w&&Y>0&&Y<h){sd.push([X,Y]);break}}}
  S.E=[];S.Q=sd.map((s,i)=>{let P=[[0,0],[w,0],[w,h],[0,h]].map(p=>[...p,-1]);sd.forEach((o,j)=>{if(j===i)return;const mx=(s[0]+o[0])/2,my=(s[1]+o[1])/2,nx=o[0]-s[0],ny=o[1]-s[1],D=p=>(p[0]-mx)*nx+(p[1]-my)*ny,n=[];for(let k=0;k<P.length;k++){const a=P[k],b=P[(k+1)%P.length],da=D(a),db=D(b);if(da<=0)n.push(a);if(da<=0!==db<=0){const u=da/(da-db);n.push([a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,da<=0?j:a[2]])}}P=n});
    P.forEach((a,k)=>{const b=P[(k+1)%P.length];if(a[2]>i)S.E.push({a,b,d:Math.hypot((a[0]+b[0])/2-ix,(a[1]+b[1])/2-iy)/h,k:R()})});
    const cx=P.reduce((z,p)=>z+p[0],0)/P.length,cy=P.reduce((z,p)=>z+p[1],0)/P.length,dx=cx-ix,dy=cy-iy,d=Math.hypot(dx,dy)||1,v=(170+R()*330)*(1.25-.6*d/h);return{P,cx,cy,dx:dx/d,dy:dy/d,x:0,y:0,vx:dx/d*v*1.25+(R()-.5)*90,vy:dy/d*v*.8-150-R()*190,r:0,vr:(R()-.5)*8,f:0,vf:(R()-.5)*15,z:.9+R()*.35,fl:S.floor+(R()-.35)*S.H*.05}});S.O=cvs(w,h);S.ix=ix;S.iy=iy}
function cell(x,q,sh){x.beginPath();q.P.forEach((p,i)=>x[i?'lineTo':'moveTo'](p[0]-q.cx,p[1]-q.cy));x.closePath();x.save();x.clip();x.drawImage(S.T,-q.cx,-q.cy);if(sh){x.fillStyle=sh>0?`rgba(255,240,205,${sh})`:`rgba(4,6,14,${-sh})`;x.fillRect(-S.cw,-S.ch,S.cw*2,S.ch*2)}x.restore()}
function drB(x,q,dt,X,Y,Z){const s=S.H/900,TB=.98;if(q<0){shadow(x,X,Y,Z,.75,.42);return put(x,S.T,X,Y,Z)}
  if(q<TB){shadow(x,X,Y,Z,.75,.42);if(!S.b0){S.b0=1;LOG('ad-c1');deb(X,Y,14)}if(q>.5&&!S.b1){S.b1=1;LOG('ad-c2');deb(X,Y,26)}
    const f1=.3*sm(0,.09,q),f2=.95*sm(.5,.68,q),o=S.O.getContext('2d');o.globalCompositeOperation='source-over';o.clearRect(0,0,S.cw,S.ch);
    if(f2>0)S.Q.forEach(c=>{const m=sm(.5,.7,q)*2.2*s;o.save();o.translate(c.cx+c.dx*m*c.z,c.cy+c.dy*m*c.z);cell(o,c,(c.z-1.07)*.9*sm(.5,.6,q));o.restore()});else o.drawImage(S.T,0,0);
    o.globalCompositeOperation='source-atop';o.lineCap='round';S.E.forEach(e=>{const on=e.d<f2||e.k<.6&&e.d<f1;if(!on)return;const w=(1-e.d*.6)*(f2>0?2.8:2.8)*s;o.strokeStyle='rgba(5,5,10,.95)';o.lineWidth=w;o.beginPath();o.moveTo(e.a[0],e.a[1]);o.lineTo(e.b[0],e.b[1]);o.stroke();o.strokeStyle='rgba(255,236,196,.8)';o.lineWidth=w*.4;o.beginPath();o.moveTo(e.a[0]+w*.6,e.a[1]+w*.6);o.lineTo(e.b[0]+w*.6,e.b[1]+w*.6);o.stroke()});
    let jx=0,jy=0;if(q>.5){const z=q-.5,k=7*Math.exp(-z*9)+3.2*sm(.2,.48,z);jx=Math.sin(q*97)*k*s;jy=Math.cos(q*113)*k*s}put(x,S.O,X+jx,Y+jy,Z);
    const fl=Math.max(0,1-q/.13)*.8+(q>.5?Math.max(0,1-(q-.5)/.13):0);flash(x,X,Y,fl,.5);return}
  if(!S.b2){S.b2=1;LOG('ad-b');S.Q.forEach(c=>{c.x=X-S.cw/2+c.cx;c.y=Y-S.ch/2+c.cy});deb(X,Y,130);for(let i=0;i<26;i++)S.P.push({k:2,x:X+(R()-.5)*S.cw,y:Y+(R()-.5)*S.ch,vx:(R()-.5)*260,vy:(R()-.5)*160,l:0,m:.9+R()*.9,s:26+R()*40,p:0})}
  const g=q-TB,fo=1-sm(1.5,2.6,g);if(fo>0)S.Q.forEach(c=>{if(!c.rest){c.vy+=1350*dt;c.x+=c.vx*s*dt;c.y+=c.vy*s*dt;c.r+=c.vr*dt;c.f+=c.vf*dt;if(c.y>c.fl&&c.vy>0){if(c.vy>260){c.vy*=-.24;c.vx*=.5;c.vf*=.4;c.vr*=.5;if(R()<.4)S.P.push({k:2,x:c.x,y:c.fl,vx:(R()-.5)*50,vy:-12,l:0,m:.7,s:12+R()*12,p:0})}else{c.rest=1;c.y=c.fl}}}
    let k=Math.cos(c.f);if(c.rest){c.q=Math.min(1,(c.q||0)+dt*6);k=lerp(k,.3*(k<0?-1:1),c.q)}x.save();x.globalAlpha=fo;x.translate(c.x,c.y);x.scale(c.z,c.z*(Math.abs(k)<.06?.06:k));x.rotate(c.r);
    if(k>=0)cell(x,c,Math.max(-.55,Math.min(.42,(k-1)*.75+(Math.sin(c.f*2+c.r)>.95?.45:0))));else{x.beginPath();c.P.forEach((p,i)=>x[i?'lineTo':'moveTo'](p[0]-c.cx,p[1]-c.cy));x.closePath();x.fillStyle='#1a2036';x.fill()}
    x.beginPath();c.P.forEach((p,i)=>x[i?'lineTo':'moveTo'](p[0]-c.cx,p[1]-c.cy));x.closePath();x.strokeStyle='rgba(240,212,140,.55)';x.lineWidth=1.1*s;x.stroke();x.restore()});flash(x,X,Y,Math.max(0,1-g/.2),1.5)}
const flash=(x,X,Y,a,k)=>{if(a<=0)return;x.save();x.globalCompositeOperation='lighter';x.globalAlpha=a*.75;const r=S.ch*.5*k,cx=X-S.cw/2+S.ix,cy=Y-S.ch/2+S.iy;x.drawImage(spr('255,226,170'),cx-r,cy-r,r*2,r*2);x.restore()};
const deb=(X,Y,n)=>{for(let i=0;i<n;i++){const a=R()*6.283,v=60+R()*420;S.P.push({k:R()<.5?0:1,c:[230,195,110],b:R(),r:14,x:X-S.cw/2+S.ix+(n>60?(R()-.5)*S.cw*.8:0),y:Y-S.ch/2+S.iy+(n>60?(R()-.5)*S.ch*.8:0),vx:Math.cos(a)*v,vy:Math.sin(a)*v-90,g:620,l:0,m:.6+R()*.9,s:1.4+R()*3,p:R()*9})}};
/* C : elle se décompose */
function iniC(){const w=S.cw,h=S.ch,n=w*h,d=S.T.getContext('2d').getImageData(0,0,w,h);S.D=d.data;S.O=cvs(w,h);S.I=S.O.getContext('2d').createImageData(w,h);const G=[];for(let i=0;i<4;i++){const a=new Float32Array(4225);for(let j=0;j<4225;j++)a[j]=R();G.push(a)}
  const no=(g,X,Y)=>{const i=X|0,j=Y|0,u=X-i,v=Y-j,a=u*u*(3-2*u),b=v*v*(3-2*v),f=(p,q)=>g[(q&63)*65+(p&63)];return lerp(lerp(f(i,j),f(i+1,j),a),lerp(f(i,j+1),f(i+1,j+1),a),b)};
  const T=S.H_=new Float32Array(n);let lo=9,hi=-9;for(let y=0;y<h;y++)for(let X=0;X<w;X++){const u=X/w,v=y/h,z=no(G[0],u*4,v*6)*.5+no(G[1],u*10,v*15)*.27+no(G[2],u*26,v*40)*.15+no(G[3],u*60,v*62)*.08,t=(1-u)*.36+v*-.62+.62+z*.95;T[y*w+X]=t;if(t<lo)lo=t;if(t>hi)hi=t}for(let i=0;i<n;i++)T[i]=(T[i]-lo)/(hi-lo);
  const o=[];for(let i=0;i<n;i++)if(S.D[i*4+3]>120)o.push(i);S.ord=o.sort((a,b)=>T[a]-T[b]);S.oi=0}
function drC(x,q,dt,X,Y,Z){const p=q<=0?-.12:-.1+1.12*Math.pow(Math.min(1,q/2.7),.86);shadow(x,X,Y,Z,.75*(1-sm(.5,1,p)),.42*(1-sm(0,.6,p)));if(q<=0)return put(x,S.T,X,Y,Z);if(!S.c0){S.c0=1;LOG('ad-d')}
  const w=S.cw,h=S.ch,D=S.D,I=S.I.data,T=S.H_,n=w*h;for(let i=0;i<n;i++){const e=T[i]-p,k=i*4;if(e<0){I[k+3]=0;continue}let r=D[k],g=D[k+1],b=D[k+2];if(e<.13){const c=1-(e-.028)/.102,z=e<.028?1:c*c*.85;r*=1-z*.85;g*=1-z*.88;b*=1-z*.88;if(e<.028){const f=1-e/.028;r=255;g=90+f*145;b=20+f*120}else if(e<.05){const f=1-(e-.028)/.022;r+=210*f;g+=58*f;b+=8*f}}I[k]=r;I[k+1]=g;I[k+2]=b;I[k+3]=D[k+3]}
  S.O.getContext('2d').putImageData(S.I,0,0);put(x,S.O,X,Y,Z);const A=S.ord,L=X-w/2,U=Y-h/2,st=Math.round(26*(S.H/900)**2)||1;for(;S.oi<A.length&&T[A[S.oi]]<p;S.oi++){if(S.oi%st)continue;const i=A[S.oi],px=i%w,py=(i/w)|0,fire=R()<.13;
    S.P.push({k:fire?0:1,c:[D[i*4],D[i*4+1],D[i*4+2]],b:R(),r:(R()-.5)*12,x:L+px,y:U+py,vx:10+R()*50,vy:-15-R()*55,ax:120+R()*190,g:-30-R()*70,w:46,l:0,m:1+R()*1.5,s:fire?1.5+R()*2:2.2+R()*4,p:R()*9})}}
const st=document.createElement('style');st.textContent=`.addk{position:absolute;inset:0;z-index:3;opacity:0;pointer-events:none;background:radial-gradient(ellipse at 50% 46%,rgba(5,7,14,.25),rgba(5,7,14,.78) 75%)}
.adt{position:absolute;left:0;right:0;top:45%;transform:translateY(-50%);z-index:5;text-align:center;animation:adt .9s both}.adt.low{top:78.5%}.adt h2{margin:0;font:700 calc(64*var(--b))/1.1 Cinzel,serif;color:#F3EAD6;text-shadow:0 2px 8px #000,0 0 40px #000,0 0 80px #000}.adt.low h2{font-size:calc(48*var(--b))}
.adt p{margin:calc(12*var(--b)) 0 0;font:600 calc(22*var(--b))/1.3 Inter,sans-serif;color:#E0D7C2;text-shadow:0 1px 6px #000,0 0 18px #000}@keyframes adt{from{opacity:0;filter:blur(8px)}}
.adb{position:absolute!important;z-index:5;left:calc(70*var(--b));right:calc(70*var(--b));bottom:calc(24*var(--b));margin:0!important;animation:adt .7s .5s both}`;document.head.appendChild(st)})()
