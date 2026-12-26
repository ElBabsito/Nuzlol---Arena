/* Nuzlocke Arena : évolutions (22/12). « L'Embrasement » par élément, évolutions instables (glitchée, brisée, inachevée), Légende, shiny.
   Tiré des démos validées le 22/12. Chargé à la demande par index.html (window.NZEVO), aucune donnée du jeu ici. Unités : écran 1920×1080. */
window.NZEVO=(()=>{'use strict';
// Effets « évolution ratée ». effet(x, im, av, t, m, o) : x contexte 2D (toute taille), im skin raté, av inutilisé,
// t secondes, m 0 grésille / 1 fissurée / 2 inachevée, o { cadre : cadre terni inclus, p : avancée du skin en plus (0 à 0,3) }
const alea=s=>()=>(s=Math.imul(s^s>>>15,2246822519)+0x9E3779B9|0,((s^s>>>13)>>>0)/4294967296);
const M=new Map(),nv=(W,H)=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c};
function carte(im,W,H,cadre){const k=[im.src,W,H,!!cadre].join();if(M.has(k))return M.get(k);const c=nv(W,H),x=c.getContext('2d'),w=im.naturalWidth,h=im.naturalHeight,s=Math.max(W/w,H/h);
  x.imageSmoothingQuality='high';x.drawImage(im,(W-w*s)/2,(H-h*s)*(W>H?.2:0),w*s,h*s);
  if(cadre){const g=x.createLinearGradient(0,0,W,H),z=W/372;['#6d4a22','#b98f4d','#5a3517','#a0713a','#46230f'].forEach((a,i)=>g.addColorStop(i/4,a));x.strokeStyle='#0a0605';x.lineWidth=16*z;x.strokeRect(5*z,5*z,W-10*z,H-10*z);x.strokeStyle=g;x.lineWidth=7*z;x.strokeRect(5*z,5*z,W-10*z,H-10*z);x.lineWidth=1.5*z;x.strokeRect(14*z,14*z,W-28*z,H-28*z)}
  M.set(k,c);return c}
function teinte(im,W,H,cadre,coul){const k=[im.src,W,H,!!cadre,coul].join();if(M.has(k))return M.get(k);const c=nv(W,H),x=c.getContext('2d');x.drawImage(carte(im,W,H,cadre),0,0);x.globalCompositeOperation='multiply';x.fillStyle=coul;x.fillRect(0,0,W,H);M.set(k,c);return c}
function gresille(x,im,av,t,o,W,H,z){
  const p=t%2.6,fort=p<.42||(p>.62&&p<.74),r=alea(Math.floor(t*14)*97+11),d=(fort?9+r()*9:3.5)*z,c=carte(im,W,H,o.cadre);
  const R=teinte(im,W,H,o.cadre,'#ff2a2a'),C=teinte(im,W,H,o.cadre,'#00d5d5'),y0=fort?(r()-.5)*8*z:0;
  x.fillStyle='#000';x.fillRect(0,0,W,H);x.globalCompositeOperation='lighter';x.drawImage(R,-d,y0);x.drawImage(C,d,y0);x.globalCompositeOperation='source-over';
  const q=alea(5),n=fort?13:4;
  for(let i=0;i<n;i++){const f=fort?r:q,h=(8+f()*(fort?46:26))*z,y=f()*(H-h),s=((f()-.5)*(fort?120:64)+(fort?0:Math.sin(t*3+i*2)*3))*z;
    x.drawImage(c,0,y,W,h,s,y,W,h);x.globalCompositeOperation='lighter';x.globalAlpha=.55;x.drawImage(i%2?R:C,0,y,W,h,s+(i%2?9:-9)*z,y,W,h);x.globalAlpha=1;x.globalCompositeOperation='source-over'}
  const l=Math.max(3,4*z);x.fillStyle='rgba(0,0,0,.24)';for(let y=(t*22|0)%4;y<H;y+=l)x.fillRect(0,y,W,l*.4);
  const by=(t*150*z)%(H+160*z)-120*z,g=x.createLinearGradient(0,by,0,by+110*z);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,'rgba(255,235,220,.13)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,by,W,110*z);
  const nb=(fort?420:90)*W/372/z;for(let i=0;i<nb;i++){x.fillStyle=r()>.5?'rgba(255,255,255,.55)':'rgba(0,0,0,.6)';x.fillRect(r()*W,r()*H,(2+r()*(fort?16:5))*z,2*z)}}
// éclats autour d'un impact en 0,0 (unités d'une carte de 372×576)
const EC=(()=>{const r=alea(41),N=11,A=[...Array(N)].map((_,i)=>(i+r()*.85)/N*6.2832),F=[34,105,210,330,1000],J=[.3,.26,.17,.1,0],P=A.map(a=>F.map((f,j)=>{const q=j===4?f:f*(.55+r()*.95),b=a+(r()-.5)*2*J[j];return[Math.cos(b)*q,Math.sin(b)*q]})),L=[];
  for(let i=0;i<N;i++){const k=(i+1)%N,co=[0,1,2,3].filter(()=>r()<.42);let d=-1;for(const j of[...co,4]){const p=d<0?[[0,0]]:[P[i][d]];for(let n=d+1;n<=j;n++)p.push(P[i][n]);for(let n=j;n>d;n--)p.push(P[k][n]);if(d>=0)p.push(P[k][d]);
    const mx=(A[i]+(k?A[k]:A[k]+6.2832))/2,e=(j===4?4:8)*(.5+r());L.push({p,dx:Math.cos(mx)*e,dy:Math.sin(mx)*e,a:(r()-.5)*(j===4?.02:.09),f:r()*6,s:j<4&&r()>.5,l:(r()-.5)*.4});d=j}}return L})();
function fissure(x,im,av,t,o,W,H,z,k){const c=carte(im,W,H,o.cadre),cx=W>H?W*.6:W*.785,cy=W>H*1.2?H*.42:H*.68,pul=.62+.38*Math.sin(t*2.3),g=x.createRadialGradient(cx,cy,10*k,cx,cy,430*k);
  g.addColorStop(0,`rgb(255,${120+80*pul|0},70)`);g.addColorStop(.35,`rgba(225,50,25,${.65+.35*pul})`);g.addColorStop(1,`rgba(130,16,14,${.6+.4*pul})`);x.fillStyle='#1b0505';x.fillRect(0,0,W,H);x.fillStyle=g;x.fillRect(0,0,W,H);
  const se=(t%3.4)<.16?2.5*k:0,e2=z/k;
  for(const e of EC){const v=(1+.16*Math.sin(t*1.7+e.f))*k*e2;x.save();x.translate(e.dx*v+(se?Math.sin(e.f*9+t*90)*se:0),e.dy*v+(se?Math.cos(e.f*7+t*80)*se:0));
    const m=[0,1].map(i=>Math.max(0,Math.min(i?H:W,(i?cy:cx)+k*e.p.reduce((a,b)=>a+b[i],0)/e.p.length)));x.translate(...m);x.rotate(e.a);const u=1-.012*e2;x.scale(u,u);x.translate(-m[0],-m[1]);
    x.beginPath();e.p.forEach((p,i)=>x[i?'lineTo':'moveTo'](cx+p[0]*k,cy+p[1]*k));x.closePath();x.save();x.clip();x.drawImage(c,e.s?6*k:0,e.s?-5*k:0);x.fillStyle=e.l>0?`rgba(255,240,220,${e.l*.6})`:`rgba(0,0,0,${-e.l*1.5})`;x.fillRect(-W,-H,3*W,3*H);x.restore();
    x.lineWidth=1.3*z;x.strokeStyle='rgba(255,225,190,.6)';x.stroke();x.restore()}
  const r=alea(77);x.globalCompositeOperation='lighter';for(let i=0;i<22;i++){const a=r()*6.28,v=40+r()*90,q=(t*(.25+r()*.3)+r())%1;x.fillStyle=`rgba(255,${130+r()*90|0},60,${(1-q)*.9})`;x.beginPath();x.arc(cx+Math.cos(a)*v*q*1.6*k,cy+(Math.sin(a)*v*q-150*q)*k,(1+r()*2.2)*z,0,7);x.fill()}x.globalCompositeOperation='source-over'}
const buf={};
function inacheve(x,im,av,t,o,W,H,z,k){const p=t%3.2,sa=p<.3?Math.sin(p*60)*26*(1-p/.3):0,pas=5*k;
  // la frontière descend en biais ; à gauche le skin en couleurs, à droite le même en noir et blanc
  const bord=Y=>{const y=Y/k,u=Y/H;return W/2+((.33+(o.p||0)-.62*u)*372+Math.sin(y*.021+t*1.3)*15+Math.sin(y*.057-t*2.6)*8+Math.sin(y*.19+t*7)*3.5+sa)*k};
  x.drawImage(carte(im,W,H,o.cadre),0,0);const cl=W+'x'+H,B=buf[cl]=buf[cl]||nv(W,H),b=B.getContext('2d');b.clearRect(0,0,W,H);b.save();b.beginPath();b.moveTo(W+9,-9);for(let y=-9;y<=H+pas*2;y+=pas)b.lineTo(bord(y),y);b.lineTo(W+9,H+9);b.closePath();b.clip();b.drawImage(carte(im,W,H,o.cadre),0,0);b.globalCompositeOperation='saturation';b.fillStyle='#808080';b.fillRect(0,0,W,H);b.globalCompositeOperation='source-over';b.fillStyle='rgba(8,6,14,.22)';b.fillRect(0,0,W,H);b.restore();x.drawImage(B,0,0);
  x.globalCompositeOperation='lighter';x.lineJoin='round';
  for(const[l,c]of[[26,'rgba(190,20,40,.22)'],[12,'rgba(235,45,45,.4)'],[4,'rgba(255,120,90,.95)'],[1.6,'#fff0e2']]){x.strokeStyle=c;x.lineWidth=l*z;x.beginPath();for(let y=-9;y<=H+pas*2;y+=pas)x[y<0?'moveTo':'lineTo'](bord(y),y);x.stroke()}
  // un seul petit éclair de côté, de temps en temps (0,25 s toutes les 2,8 s environ)
  const n=Math.floor(t/2.8),r=alea(n*31+7),q=t-n*2.8-r()*2;if(q>0&&q<.25){let Y=(.12+r()*.76)*H,X=bord(Y),s=r()>.5?1:-1;const P=[[X,Y]];for(let i=0;i<6;i++){X+=s*(7+r()*15)*k;Y+=(r()-.5)*30*k;P.push([X,Y])}x.globalAlpha=1-q/.3;for(const[l,c]of[[6,'rgba(255,50,50,.28)'],[1.5,'rgba(255,205,180,.95)']]){x.strokeStyle=c;x.lineWidth=l*z;x.beginPath();P.forEach((a,i)=>x[i?'lineTo':'moveTo'](...a));x.stroke()}x.globalAlpha=1}
  x.globalCompositeOperation='source-over'}
// une image à moitié chargée serait gardée incomplète dans M (écran blanc, fissures empilées) : on attend qu'elle soit entière
const prete=im=>im.complete&&im.naturalWidth>0&&im.pret!==false;
function effet(x,im,av,t,m,o={}){if(!prete(im))return false;x.globalCompositeOperation='source-over';const W=x.canvas.width,H=x.canvas.height,k=W>H*1.2?H/576:W/372,z=W<H*1.2&&H<W*1.2?.95:Math.max(k,.62);x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;[gresille,fissure,inacheve][m](x,im,av,t,o,W,H,z,k);return true}

// contour ouvragé des cartes, repris de l’écran Équipe (Panorama)
const PAL={or:['#E3C275','#A9823D','#D8B463','#8F6B2F','#C9A351','#84622A','#E9CB82','#C39A4B','#A67E38','#7A5A25'],leg:['#FFF3C8','#D9AE52','#FFF0B8','#C08F38','#FBE3A0','#B98A36','#FFF8DC','#F0CE7C','#D5AF55','#A67A30'],shy:['#FFD98A','#D9661E','#FFC06A','#B4561A','#FF9A4A','#A8480F','#FFE3A6','#FFAE55','#E07A2A','#A8480F'],ko:['#C6463A','#7A1E17','#B3362B','#5E1510','#A32C22','#54120D','#D9574A','#A83328','#7F211A','#561410']};
function frame(W,H,z,pk){const w=W/z,h=H/z-(pk==='leg'?33.333333333333336:0),h0=H/z,P=PAL[pk],id='f'+W+pk,oct=(m,c)=>`M${m+c} ${m}H${w-m-c}L${w-m} ${m+c}V${h-m-c}L${w-m-c} ${h-m}H${m+c}L${m} ${h-m-c}V${m+c}z`,
 metal=(d,l)=>`<path stroke="#120C04" stroke-width="${l+5}" d="${d}"/><path stroke="url(#${id})" stroke-width="${l}" d="${d}"/><path stroke="${P[6]}" stroke-width="${l*.2}" opacity=".6" transform="translate(-.8 -.8)" d="${d}"/>`,
 gem=(x,y,a,b)=>`<g stroke="none"><path fill="#120C04" d="M${x} ${y-b-4}L${x+a+4} ${y}L${x} ${y+b+4}L${x-a-4} ${y}z"/><path fill="${P[6]}" d="M${x} ${y-b}V${y}H${x-a}z"/><path fill="${P[7]}" d="M${x} ${y-b}L${x+a} ${y}H${x}z"/><path fill="${P[8]}" d="M${x-a} ${y}H${x}V${y+b}z"/><path fill="${P[9]}" d="M${x+a} ${y}L${x} ${y+b}V${y}z"/><path fill="${P[2]}" d="M${x} ${y-b*.5}L${x+a*.5} ${y}L${x} ${y+b*.5}L${x-a*.5} ${y}z"/></g>`,
 c4=f=>[[0,0,1,1],[w,0,-1,1],[0,h,1,-1],[w,h,-1,-1]].map(q=>f(...q)).join(''),L=pk==='leg',e=122;
 return `<svg class="fm" viewBox="0 0 ${w} ${h0}" fill="none" stroke-linejoin="round" aria-hidden="true"><defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="${w}" y2="${h}">${[0,.2,.42,.62,.82,1].map((o,i)=>`<stop offset="${o}" stop-color="${P[i]}"/>`).join('')}</linearGradient></defs><path fill="#0A1122" fill-rule="evenodd" d="M0 0H${w}V${h0}H0z${oct(22,30)}"/><path stroke="#000" stroke-width="16" opacity=".28" d="${oct(30,27)}"/>${metal(oct(20,29),L?7:5)}<path stroke="${P[4]}" stroke-width="1.2" opacity=".75" d="${oct(32,24)}"/>${z<1?'':metal(c4((x,y,a,b)=>`M${x+a*42} ${y+b*e}V${y+b*76}L${x+a*76} ${y+b*42}H${x+a*e}`),2.6)+(L?'':c4((x,y,a,b)=>gem(x+a*76,y+b*76,14,14)))}${L?'':gem(w/2,20,13,17)}${L?'':gem(w/2,h-20,13,17)}</svg>`}

// Cassures communes à tous les éléments. casse(im, t, d, el, ty, com) rend l'image abîmée sur une toile.
// t secondes ; d avancée de la cassure (0 à 1) ; el numéro d'élément (EL[..].i). Même t = même image.
let CASSE = null;
function prepareCasse() {
  const petit = matchMedia('(pointer:coarse)').matches, c = nv(petit ? 960 : 1280, petit ? 540 : 720), g = c.getContext('webgl', {premultipliedAlpha: false, preserveDrawingBuffer: true}); if (!g) return null;
  const COMMUN = `precision highp float;varying vec2 v;uniform sampler2D a,b;uniform float t,d,m;uniform vec3 c,z;
  float h(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float fb(vec2 p){float r=0.,w=.5;for(int i=0;i<5;i++){r+=w*n(p);p=p*2.03+7.1;w*=.5;}return r;}
  vec4 vo(vec2 p,float j0){vec2 g=floor(p),f=fract(p),mr=vec2(0.),mg=vec2(0.);float md=9.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(float(i),float(j)),r=o+.5+(vec2(h(g+o),h(g+o+17.3))-.5)*j0-f;float D=dot(r,r);if(D<md){md=D;mr=r;mg=o;}}
    float e=9.;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 o=mg+vec2(float(i),float(j)),r=o+.5+(vec2(h(g+o),h(g+o+17.3))-.5)*j0-f;if(dot(mr-r,mr-r)>.0001)e=min(e,dot(.5*(mr+r),normalize(r-mr)));}return vec4(p+mr,e,h(g+mg+3.7));}
  vec3 S(vec2 u){return texture2D(a,clamp(u,.001,.999)).rgb;}float gr(vec3 x){return dot(x,vec3(.3,.59,.11));}
  mat2 ro(float A){return mat2(cos(A),-sin(A),sin(A),cos(A));}
  const vec2 AR=vec2(1.7778,1.);const vec2 IM=vec2(1.15,.47);
  // image tournée de A et décalée de o autour du centre c (unités écran, hauteur = 1)
  vec2 mv(vec2 w,vec2 c,vec2 o,float A){return (c+ro(A)*(w-c)-o)/AR;}
  vec3 demi(vec2 p,vec3 A,vec3 B){vec2 g=fract(p)-.5;return mix(A,B,smoothstep(.34,.3,length(g)));}`;
  // ---------- casse COMMUNE à tous les éléments : même dessin partout, l'élément ne donne que sa couleur ----------
// mode 1 éteinte (terne, l'élément s'éteint) ; 2 matière (l'élément au fond des fissures) ; 3 deux skins mêlés (l'ancien et le nouveau)
const COM = [`
  void main(){vec2 w=v*AR,q=w-IM;float R=length(q),vi=smoothstep(R-.12,R+.02,d*2.1),vf=exp(-dot(w-vec2(.88,.34),w-vec2(.88,.34))*11.),mi=1.-.45*vf;
    // éclats serrés près du choc, larges sur les bords
    float k=2.75/(.42+R*.62);vec2 p=q*k+3.3;vec4 V=vo(p,.98);vec2 cw=IM+(V.xy-3.3)/k;float H=V.w,H2=fract(H*13.7),e=V.z/k,l=(.0022+.0062*n(w*5.+2.))*vi*mi*(.6+.7*R);
    vec2 u=mv(w,cw,(vec2(H,H2)-.5)*.030*vi,(H-.5)*.10*vi);vec3 N=S(u),O=texture2D(b,clamp(u,.001,.999)).rgb,r;float vx=step(.52,fract(H*31.))*vi;
    vec3 T=vec3(gr(N))*vec3(.80,.82,.88);float pu=.5+.5*n(vec2(t*2.3,1.))*step(.35,n(vec2(t*1.1,7.)));
    if(m<1.5)r=mix(N,pow(T,vec3(.86))*1.10,.85*vi);else if(m<2.5)r=mix(N,mix(T,N,.45)*1.02,vi);else r=mix(N,mix(mix(T,N,.72)*1.08,mix(vec3(gr(O)),O,.55)*.95,vx),vi);
    r*=1.+(H-.5)*.30*vi;float pe=step(.90,fract(H*47.))*step(.33,length(cw-vec2(.88,.34)))*vi;vec3 X=vec3(.018,.018,.026);
    float fo=exp(-max(e-l,0.)*(m<1.5?80.:42.));
    if(m<1.5)X+=c*.42*pu*(.4+.6*n(w*14.));else if(m<2.5){float L=fb(w*8.+vec2(0.,-t*.25)+fb(w*6.));X=mix(c*.28,mix(c,z,smoothstep(.45,.75,L)),smoothstep(.22,.62,L));}else X+=c*.10;
    r+=c*fo*vi*(m<1.5?.06*pu:m<2.5?.14:.04);r=mix(r,m<2.5&&m>1.5?X*.75:vec3(.02,.02,.028)+c*.03,pe*.94);
    r+=vec3(.75,.78,.85)*exp(-abs(e-l*1.25)*420.)*.30*vi*(1.-pe);r=mix(r,X,smoothstep(l+.0001,l*.55,e)*vi);
    r*=1.-.32*vi*smoothstep(.45,1.15,length((v-.5)*vec2(1.5,1.2)));gl_FragColor=vec4(r,1.);}`, `
  void main(){vec2 w=v*AR;float P=mod(t,2.6),cr=max(step(P,.42),step(.62,P)*step(P,.78)),T=floor(t*14.),z1=(cr>.5?1.:.34)*d,vf=exp(-dot(w-vec2(.88,.34),w-vec2(.88,.34))*11.);
    // bandes décalées, mêmes hauteurs pour tous
    float ln=floor(v.y*26.+3.*sin(floor(v.y*7.)*2.)),hl=h(vec2(ln*.731+.17,cr*T*.617+.31)),ba=step(1.-(.26+.30*cr),hl)*d;float dx=ba*(fract(hl*37.)-.5)*(cr>.5?.26:.10)*(1.-.5*vf*(1.-cr));vec2 u=v+vec2(dx,cr*d*(h(vec2(T*.37+.1,2.))-.5)*.02);float s=.012*z1;
    vec3 N=vec3(S(u+vec2(s,0.)).r,S(u).g,S(u-vec2(s,0.)).b),O=texture2D(b,clamp(u,.001,.999)).rgb,r;float g=gr(N);vec3 G=vec3(g)*vec3(.80,.83,.90);
    // l'image hésite : quelques bandes larges repassent à l'ancien skin
    float lb=floor(v.y*9.+.6*sin(floor(t*1.3)*4.)),ho=h(vec2(lb*.913+.2,floor(t*(cr>.5?9.:1.3))*.477+.3)),vx=step(cr>.5?.45:.56,ho)*d;
    if(m<1.5){r=mix(N,G*1.12,.85*d);r=mix(r,vec3(g)*c*.95,ba*.30);}else if(m<2.5){r=mix(N,mix(G,N,.5)*1.12,d);r=mix(r,vec3(g)*mix(c,z,.25)*1.35,ba*.72);}else r=mix(N,mix(mix(G,N,.7)*1.15,mix(vec3(gr(O)),O,.6)*1.0,vx),d);
    vec2 ig=floor(v*vec2(32.,18.));float bl=step(.982-.035*cr,h(ig*.317+T*cr*.21+.4));r=mix(r,vec3(.03)+(m<2.5&&m>1.5?c*.55:c*.12),bl*d);
    r*=1.-.12*step(.5,fract(v.y*180.))*d;r+=(h(floor(v*vec2(320.,180.))+fract(T*.173)*9.)-.5)*(.05+.06*cr)*d;
    r*=1.-.18*d*smoothstep(.45,1.15,length((v-.5)*vec2(1.5,1.2)));gl_FragColor=vec4(r,1.);}`];
  const sh = (ty, s) => { const o = g.createShader(ty); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) console.error(g.getShaderInfoLog(o)); return o };
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0);
  const vs = sh(g.VERTEX_SHADER, 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;v.y=1.-v.y;gl_Position=vec4(p,0.,1.);}'), PG = {}, TX = new Map();
  // un petit programme par élément et par casse, compilé à la première utilisation
  const prog = (e, ty) => PG[e + '_' + ty] ??= (() => { const p = g.createProgram(); g.attachShader(p, vs); g.attachShader(p, sh(g.FRAGMENT_SHADER, `#define E ${e}\n` + COMMUN + COM[ty - 2])); g.bindAttribLocation(p, 0, 'p'); g.linkProgram(p); return {p, b: g.getUniformLocation(p, 'b'), m: g.getUniformLocation(p, 'm'), c: g.getUniformLocation(p, 'c'), z: g.getUniformLocation(p, 'z'), a: g.getUniformLocation(p, 'a'), t: g.getUniformLocation(p, 't'), d: g.getUniformLocation(p, 'd')} })();
  const texte = im => { let x = TX.get(im); if (!x) { TX.set(im, x = g.createTexture()); g.bindTexture(g.TEXTURE_2D, x); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, im); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v) } else g.bindTexture(g.TEXTURE_2D, x) };
  // com = {av : ancien skin, mode, c, d : couleurs de l'élément} pour la casse commune
  const f = (im, t, d, e, ty, com) => { const P = prog(0, ty + 2); g.viewport(0, 0, c.width, c.height); g.useProgram(P.p); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); g.activeTexture(g.TEXTURE0); texte(im); if (com) { g.activeTexture(g.TEXTURE1); texte(com.av); g.uniform1i(P.b, 1); g.uniform1f(P.m, com.mode); g.uniform3f(P.c, ...com.c.map(v => v / 255)); g.uniform3f(P.z, ...com.d.map(v => v / 255)); g.activeTexture(g.TEXTURE0) }
    g.uniform1i(P.a, 0); g.uniform1f(P.t, t); g.uniform1f(P.d, d); g.drawArrays(g.TRIANGLES, 0, 3); return c };
  f.libere = () => { TX.forEach(o => g.deleteTexture(o)); TX.clear() }; return f;
}

const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),sm=(a,b,v)=>{v=cl((v-a)/(b-a));return v*v*(3-2*v)},lin=(a,b,v)=>cl((v-a)/(b-a)),out=v=>1-(1-v)**3;
const TAU=Math.PI*2,OR=[255,222,140],ROUGE=[255,58,42],ORANGE=[255,138,46];
const rgb=(c,a=1)=>`rgba(${c[0]},${c[1]},${c[2]},${a})`;
// c = couleur du front, d = couleur seconde
const EL={feu:{j:0.42,q:1.15,i:0,c:[255,120,40],d:[255,214,130]},glace:{j:0.74,q:1.5,i:1,c:[105,190,255],d:[226,246,255]},nature:{j:0.5,q:1.12,i:2,c:[255,120,175],d:[120,205,95]},ombre:{j:0.36,q:1,i:3,c:[214,22,44],d:[92,10,26]},machine:{j:0.52,q:1.2,i:4,c:[40,215,255],d:[255,60,190]},etoiles:{j:0.4,q:1.3,i:5,c:[255,120,225],d:[120,175,255]},eau:{j:0.62,q:1.3,i:6,c:[38,150,235],d:[225,248,255]},lumiere:{j:0.5,q:1.25,i:7,c:[255,196,92],d:[255,246,220]},acier:{j:0.5,q:1.22,i:8,c:[150,185,225],d:[255,255,255]},victoire:{j:0.42,q:1.2,i:9,c:[255,200,80],d:[90,150,255]},farce:{j:0.52,q:1.35,i:10,c:[255,70,150],d:[255,222,50]}};
const IMG={},FR={};let GL=null,SEC=1;
const charge=async u=>{if(IMG[u])return IMG[u];const i=new Image;i.src=u;i.pret=false;await i.decode();i.pret=true;return IMG[u]=i};
async function prepare(){const s=frame(1920,1080,1.5,'leg').replace('<svg class="fm"','<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"'),i=new Image;i.src='data:image/svg+xml,'+encodeURIComponent(s);await i.decode();const c=nv(1920,1080),q=c.getContext('2d');q.drawImage(i,0,0,1920,1080);/* la pierre (image Gemini, tools/evolution/pierre.py), posée sur la barre du bas */const p=await charge('img/renc/legende-pierre.webp').catch(()=>null);if(p){q.shadowColor='rgba(0,0,0,.75)';q.shadowBlur=14;q.shadowOffsetY=4;q.drawImage(p,775,920.244,370,159.511);q.shadowColor='transparent'}FR.big=c;GL=brule();CASSE=prepareCasse()}
const el=nv(1280,720);
// ---------- lumière ----------
const GS={};
function lueur(x,X,Y,r,c,a){if(a<=.004)return;const k=c.join();let g=GS[k];if(!g){g=GS[k]=nv(256,256);const y=g.getContext('2d'),q=y.createRadialGradient(128,128,0,128,128,128);[[0,1],[.12,.72],[.3,.33],[.6,.08],[1,0]].forEach(([o,v])=>q.addColorStop(o,rgb(c,v)));y.fillStyle=q;y.fillRect(0,0,256,256)}x.globalCompositeOperation='lighter';x.globalAlpha=cl(a);x.drawImage(g,X-r,Y-r,r*2,r*2);x.globalAlpha=1;x.globalCompositeOperation='source-over'}
function etoile(x,X,Y,r,c,a){if(a<=.01)return;x.globalCompositeOperation='lighter';x.globalAlpha=cl(a);for(const[h,v]of[[1,.055],[.045,.62]]){const g=x.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,'#fff');g.addColorStop(.3,rgb(c,.7));g.addColorStop(1,rgb(c,0));x.save();x.translate(X,Y);x.scale(r*h,r*v);x.fillStyle=g;x.fillRect(-1,-1,2,2);x.restore()}x.globalAlpha=1;x.globalCompositeOperation='source-over';lueur(x,X,Y,r*.5,c,a)}
function rayons(x,X,Y,R,c,a,t,n=14){if(a<=.01)return;const r=alea(19);x.save();x.translate(X,Y);x.globalCompositeOperation='lighter';x.globalAlpha=cl(a);const g=x.createRadialGradient(0,0,90,0,0,R);g.addColorStop(0,rgb(c,0));g.addColorStop(.22,rgb(c,.5));g.addColorStop(1,rgb(c,0));x.fillStyle=g;for(let i=0;i<n;i++){const A=(i+r()*.6)/n*TAU+t*(i%2?.07:-.05),w=.03+r()*.075;x.beginPath();x.moveTo(0,0);x.lineTo(Math.cos(A-w)*R,Math.sin(A-w)*R);x.lineTo(Math.cos(A+w)*R,Math.sin(A+w)*R);x.fill()}x.restore();x.globalAlpha=1;x.globalCompositeOperation='source-over'}
// étincelles projetées : traits courts, freinage et chute
function gerbe(x,X,Y,u,n,v,c,g=900,seed=3){if(u<=0||u>1.5)return;const r=alea(seed);x.globalCompositeOperation='lighter';x.lineCap='round';for(let i=0;i<n;i++){const a=r()*TAU,s=v*(.2+r()*.95),L=.5+r()*.95,w=1.2+r()*3.4,q=u/L;if(q>=1){continue}const f=w=>{const d=(1-Math.exp(-2.6*w))/2.6;return[X+Math.cos(a)*s*d,Y+Math.sin(a)*s*d+g*w*w*.5]},A=f(u),B=f(Math.max(0,u-.035));x.strokeStyle=rgb([255,c[1]+(255-c[1])*(1-q)*.7|0,c[2]+(230-c[2])*(1-q)*.7|0],(1-q)**.7);x.lineWidth=w*(1-q*.6);x.beginPath();x.moveTo(...A);x.lineTo(...B);x.stroke()}x.globalCompositeOperation='source-over'}
// braises qui montent en continu
function braises(x,t,n,c,a,h=1){if(a<=.01)return;const r=alea(61);x.globalCompositeOperation='lighter';for(let i=0;i<n;i++){const X0=r()*1920,v=60+r()*210,p=r(),L=1080*h+80,q=((t*v/L+p)%1),X=X0+Math.sin(t*(.6+r())+i)*34,Y=1100-q*L,z=1.3+r()*3.6;x.fillStyle=rgb(c,a*(1-q)*(.45+.55*Math.sin(t*7+i*2)**2));x.beginPath();x.arc(X,Y,z,0,TAU);x.fill()}x.globalCompositeOperation='source-over'}
const eclair=(x,a,c='255,248,228')=>{if(a>.004){x.fillStyle=`rgba(${c},${cl(a)})`;x.fillRect(-60,-60,2040,1200)}};
const secoue=(x,t,L,f)=>{let s=0;for(const[h,v]of L)if(t>=h)s+=v*Math.exp(-(t-h)*7);s*=f;x.translate(Math.sin(t*71)*s,Math.cos(t*83)*s)};

// ---------- les huit révélations ----------
function brule(){const pt=matchMedia('(pointer:coarse)').matches,c=nv(pt?960:1280,pt?540:720),g=c.getContext('webgl',{premultipliedAlpha:false,preserveDrawingBuffer:true});if(!g)return null;
  const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(o));return o},P=g.createProgram();
  g.attachShader(P,sh(g.VERTEX_SHADER,'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;v.y=1.-v.y;gl_Position=vec4(p,0.,1.);}'));
  g.attachShader(P,sh(g.FRAGMENT_SHADER,`precision highp float;varying vec2 v;uniform sampler2D a,b;uniform float t,q,m,z,k,s,y,j,x;float ge=0.;uniform vec3 c,d;
  float h(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float fb(vec2 p){float r=0.,w=.5;for(int i=0;i<5;i++){r+=w*n(p);p=p*2.03+7.1;w*=.5;}return r;}
  vec2 A2=vec2(1.7778,1.);
  // cellules : xy = centre de la plus proche, z = distance au bord, w = hasard de la cellule
  vec4 vo(vec2 p){vec2 g=floor(p),f=fract(p),mr=vec2(0.),mg=vec2(0.);float md=9.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(float(i),float(j)),r=o+vec2(h(g+o),h(g+o+17.3))*.8+.1-f;float D=dot(r,r);if(D<md){md=D;mr=r;mg=o;}}
    float e=9.;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 o=mg+vec2(float(i),float(j)),r=o+vec2(h(g+o),h(g+o+17.3))*.8+.1-f;if(dot(mr-r,mr-r)>.0001)e=min(e,dot(.5*(mr+r),normalize(r-mr)));}
    return vec4(p+mr,e,h(g+mg+3.7));}
  vec4 vs(vec2 p){vec2 g=floor(p),f=fract(p),mr=vec2(0.),mg=vec2(0.);float md=9.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(float(i),float(j)),r=o+vec2(h(g+o),h(g+o+17.3))*.8+.1-f;float D=dot(r,r);if(D<md){md=D;mr=r;mg=o;}}return vec4(p+mr,0.,h(g+mg+3.7));}
  vec3 SA(vec2 u){return texture2D(a,u).rgb;}vec3 SB(vec2 u){return texture2D(b,u).rgb;}
  float ray(vec2 w){return length(w-vec2(.889,.42))*.9;}
  // m : 0 parcours propre à l'élément, 1 depuis le centre (Légende), 2 à 4 évolution instable : le front s'arrête (q = .5) là où l'image casse
  float bo(float Y){float a=Y*576.;return .5+((.33-.62*Y)*372.+sin(a*.021+t*1.3)*15.+sin(a*.057-t*2.6)*8.+sin(a*.19+t*7.)*3.5)*1.25/1280.;}
  float FD(float na,float ra,vec2 p){if(m<.5)return na;if(m<1.5)return ra;if(m<2.5)return .5+(p.x-bo(p.y))*.85;if(m<3.5){vec2 g=(p-vec2(.6,.42))*A2;float A=atan(g.y,g.x);return length(g)*(.36+.62*pow(abs(fract(A*1.7507+.12*sin(A*3.+1.))-.5)*2.,.8))+.0*A;}return .5+(p.x-.5)*.75+(h(vec2(floor(p.y*24.),3.))-.5)*.5;}
  float gr(vec3 x){return dot(x,vec3(.3,.59,.11));}
  float aig(vec2 w){float r=0.;for(int i=0;i<4;i++){float A=float(i)*.785+.3;vec2 p=mat2(cos(A),-sin(A),sin(A),cos(A))*w;r=max(r,pow(1.-abs(2.*n(p*vec2(5.,62.)+float(i)*9.)-1.),6.)*n(p*vec2(7.,16.)+float(i)*3.)*smoothstep(.3,.62,n(w*4.5+float(i)*11.))*1.35);}return r;}
  void main(){vec2 w=v*A2,u=(v-vec2(.5,.38))/z+vec2(.5,.38);vec3 r;float f=fb(w*4.+vec2(0.,t*.12));
  if(s<.5){// feu : il monte et consume l'image
    float e=q-(FD((1.-v.y)*.86+(v.x-.5)*.1,ray(w),v)+(f-.5)*.62*y);vec2 o=vec2(fb(w*9.+t*1.7)-.5,fb(w*9.-t*1.7)-.5)*.03*exp(-abs(e)*14.);
    vec3 A=SA(u+o)*mix(1.,.12,smoothstep(-.17,-.01,e)),B=SB(u+o)+c*.75*exp(-max(e,0.)*7.)*k;r=mix(A,B,smoothstep(-.004,.004,e));
    r+=(c*exp(-abs(e)*17.)*.95*(.75+.25*n(w*22.+vec2(0.,t*6.)))+vec3(1.,.93,.78)*exp(-abs(e)*75.)*1.15)*k;
    ge=e;
  }else if(s<1.5){// glace : le givre prend depuis les bords, recouvre tout, puis fond et laisse le nouveau skin
    float bg=mix(min(min(w.x,1.7778-w.x),min(w.y,1.-w.y))*1.75,1.-length((v-.5)*vec2(1.45,1.4)),.7),nr=m>1.5?.55:1.,F=FD(bg*.95+.22,ray(w)*.95+.1,v)+(f-.5)*.5*y,e=q-F,ai=aig(w*1.6);
    float gv=smoothstep(-.34*nr,-.04*nr,e+(ai-.3)*.16*nr)*(1.-smoothstep(.0,.42*nr,e-(ai-.2)*.14*nr))*k,den=.5+.32*fb(w*7.)+.75*ai;
    vec2 o=(vec2(fb(w*8.),fb(w*8.+4.))-.5)*.05*gv;r=mix(SA(u+o),SB(u+o),smoothstep(-.05,.05,e));r=mix(r,mix(c,d,.35+.65*clamp(den,0.,1.)),clamp(gv*den*1.15,0.,.94));
    r+=d*ai*.55*exp(-abs(e+.22)*8.)*k+d*ai*.5*exp(-max(e,0.)*3.2)*step(0.,e)*k;r=mix(r,r*vec3(.86,.96,1.1),exp(-max(e,0.)*1.5)*k);
    ge=e;
  }else if(s<2.5){// nature : une nappe de feuilles et de pétales balaie l'image
    float e=q-(FD(dot(v,vec2(.72,-.28))+.28,ray(w),v)+(f-.5)*.34*y);r=mix(SA(u),SB(u),smoothstep(-.02,.02,e));r+=c*.28*exp(-max(e,0.)*5.)*step(0.,e)*k;
    for(int i=0;i<3;i++){float I=float(i),S=8.+I*4.5;vec2 P=(w+vec2(-t*(.16+.05*I),sin(t*.9+I*2.)*.03))*S+I*13.7;vec4 V=vs(P);vec2 g=P-V.xy;float A=V.w*6.28+sin(t*1.4+V.w*30.)*.7;g=mat2(cos(A),-sin(A),sin(A),cos(A))*g;
      float L=length(g*vec2(1.,2.1))+abs(g.x)*.16,pr=.2-abs(e+(V.w-.5)*.2)*(1.1);float fe=smoothstep(.0,.03,min(pr*2.6,.5)-L)*k;
      vec3 K=mix(d*vec3(.55,.75,.5),mix(c,vec3(1.,.86,.92),V.w),step(.42,fract(V.w*5.1+I*.37)));K*=.62+.5*fract(V.w*9.)+.35*exp(-abs(g.y)*46.);r=mix(r,K*(.72+.14*I),fe);}
    ge=e;
  }else if(s<3.5){// ombre : les ténèbres se referment sur le champion, puis se retirent
    vec2 p=w*2.6+vec2(fb(w*3.+t*.25),fb(w*3.-t*.2)+t*.1)*1.7;float g=fb(p),bd=1.-length((v-vec2(.5,.42))*vec2(1.5,1.35)),e=m<1.5?q*1.55-(mix(bd,ray(w),m)*.75+(g-.5)*1.1+.12):(q-FD(0.,0.,v)-(g-.5)*.7*y)*1.5;
    vec3 A=SA(u+(g-.5)*.05*smoothstep(-.6,0.,e))*(1.-smoothstep(-.42,-.05,e)),B=SB(u+(g-.5)*.05*exp(-max(e,0.)*4.)*k)*mix(1.,smoothstep(.12,.7,e),k);r=mix(A,B,step(0.,e));
    float rd=pow(1.-abs(2.*n(p*2.4+t*.3)-1.),7.);r+=(c*rd*1.25*exp(-abs(e-.05)*5.5)+mix(c,d,.5)*g*.55*exp(-abs(e)*4.)+c*exp(-abs(e-.02)*34.)*.8)*k;
    ge=e;
  }else if(s<4.5){// machine : balayage, l'image se recompose par blocs
    vec2 G=vec2(64.,36.),g=floor(v*G),bg=floor(v*G/4.);float R=h(g+3.),R2=h(bg+9.),e=m<1.5?q*1.05-(mix(g.x/G.x,ray((g+.5)/G*A2),m)*.82+R2*.2+R*.12):q-(FD(0.,0.,(g+.5)/G)+(R2*.2+R*.12-.16)*max(y,.3)),ti=floor(t*20.);
    vec2 o=vec2((h(vec2(bg.y,ti))-.5)*.09*exp(-abs(e)*11.),0.)*k;vec3 A=SA(u+o);A.r=mix(A.r,SA(u+o+vec2(.014,0.)).r,smoothstep(-.4,0.,e)*k);A.b=mix(A.b,SA(u+o-vec2(.014,0.)).b,smoothstep(-.4,0.,e)*k);
    vec3 B=SB(e<.1?mix(u,(g+.5)/G,.85*k):u+o);r=mix(A,B,step(0.,e));vec2 l=abs(fract(v*G)-.5);float gr=step(.44,max(l.x,l.y));
    float al=step(.45,h(g+ti));r+=(mix(c,d,step(.8,R))*exp(-abs(e)*15.)*(.25+.8*al)+c*gr*exp(-abs(e)*5.5)*.55+vec3(.9,1.,1.)*exp(-abs(e)*70.)*.6)*k;r+=c*.1*step(.5,fract(v.y*180.+t*3.))*exp(-abs(e)*4.)*k;
    ge=e;
  }else if(s<5.5){// étoiles : des points de lumière s'allument, grossissent et se fondent les uns dans les autres
    vec2 p=w-vec2(.889,.42);float A=atan(p.y,p.x),R=length(p),S=13.,sp=sin(A*2.+R*9.-t*1.5)*.1*y;float G=q-(FD(R*.8+sp,R*.8,v)+(f-.5)*.4*y);
    float re=smoothstep(-.02,.3,G),ha=0.,tw=0.;for(int i=0;i<2;i++){float I=float(i);vec4 V=vs(w*(S+I*8.)+I*31.);float L=length(w*(S+I*8.)+I*31.-V.xy),go=G+.24-V.w*.26,ry=clamp(go*2.4,0.,.62);
      float dq=smoothstep(ry,ry*.25,L)*step(.001,ry);re=max(re,dq*smoothstep(0.,.2,go));ha+=dq*exp(-max(G,0.)*5.);tw+=exp(-L*15.)*pow(.5+.5*sin(t*6.+V.w*40.),3.);}
    vec3 K=mix(c,d,smoothstep(.35,.65,n(w*3.+t*.3)));r=mix(SA(u)*mix(1.,.3,smoothstep(-.6,.1,G)*k),SB(u)+K*.4*exp(-max(G,0.)*3.)*k,re);
    r+=(K*ha*.5+vec3(1.)*tw*exp(-abs(G)*2.2)*1.1+K*.34*fb(p*5.+vec2(cos(A*2.),sin(A*2.))+t*.3)*exp(-abs(G)*2.4))*k;
    ge=G;
  }else if(s<6.5){// eau : la marée monte, l'image apparaît sous la surface
    float W=sin(w.x*5.+t*2.6)*.035+sin(w.x*11.-t*3.7)*.016+sin(w.x*23.+t*5.)*.006+(fb(vec2(w.x*3.,t*.8))-.5)*.16,e=m<1.5?q*.95-(mix(1.-v.y,ray(w),m)*1.05+W):q-FD(0.,0.,v)-W*max(y,.3);
    float pf=exp(-max(e,0.)*1.7)*k;vec2 o=vec2(sin(w.y*26.+t*4.+fb(w*5.)*5.),cos(w.x*22.-t*3.5))*.013*pf;float ca=pow(1.-abs(2.*n(w*9.+vec2(fb(w*4.+t*.5)*1.6,t*.7))-1.),2.6);
    vec3 A=SA(u)*mix(1.,.72,smoothstep(-.3,0.,e)*k),B=mix(SB(u+o),c*.55+SB(u+o)*c*.9,pf*.62)+mix(c,d,.6)*ca*.26*pf;r=mix(A,B,smoothstep(-.003,.003,e));
    float ec=exp(-max(e,0.)*(15.+22.*n(w*vec2(16.,24.)-vec2(0.,t*2.))))*step(0.,e)*(.45+.75*n(w*46.+t*2.5));r+=(d*ec+d*exp(-abs(e)*95.)*.9)*k;
    ge=e;
  }else if(s<7.5){// lumière : une lame d'or traverse l'écran
    float e=q-(FD(v.x*.86+(1.-v.y)*.22,ray(w),v)+(f-.5)*.07*y);float st=n(vec2((w.y+w.x*.27)*26.,t*.6))*n(vec2((w.y+w.x*.27)*7.+4.,t*.3));
    vec3 A=SA(u)*mix(1.,.55,smoothstep(-.5,0.,e)*k),B=SB(u)+c*.55*exp(-max(e,0.)*4.)*k;r=mix(A,B,smoothstep(-.03,.03,e));r+=(c*exp(-abs(e)*9.)*.5+d*exp(-abs(e)*46.)*1.1+mix(c,d,.5)*st*1.7*exp(-max(e,0.)*3.2)*step(0.,e))*k;
    ge=e;
  }else if(s<8.5){// acier : des coups de lame tranchent l'image en bandes, l'une après l'autre
    float pr=(v.x*.86+v.y*.5)/1.36*6.,id=floor(pr),fr=fract(pr),or=mod(id*5.+2.,6.),al=mod(id,2.)<.5?v.y:1.-v.y,e=q-FD((or*.16+al*.2)*.98,ray(w)+(h(vec2(id,2.))-.5)*.2,v),x=min(fr,1.-fr);
    vec2 o=vec2(.29,-.5)*(mod(id,2.)*2.-1.)*exp(-max(e,0.)*13.)*.16*k*step(m,1.5);r=mix(SA(u)*mix(1.,.62,smoothstep(-.3,0.,e)*k),SB(u+o),step(0.,e));
    r+=(d*exp(-abs(e)*70.)*1.4+c*exp(-abs(e)*13.)*.6+d*exp(-x*46.)*exp(-max(e,0.)*4.5)*step(0.,e)*step(m,1.5)*1.1+c*.35*exp(-max(e,0.)*7.)*step(0.,e))*k;
    ge=e;
  }else if(s<9.5){// victoire : des projecteurs s'ouvrent en éventail
    vec2 p=w-vec2(.889,1.28);float A=atan(p.x,-p.y),e=q-(FD(abs(A)*1.05+.05,ray(w),v)+(f-.5)*.08*y),fa=pow(.5+.5*sin(A*17.+sin(t*.9)*3.),4.)+pow(.5+.5*sin(A*11.-t*1.7),6.);
    r=mix(SA(u)*mix(1.,.42,smoothstep(-.6,0.,e)*k),SB(u),smoothstep(-.03,.03,e));r+=(d*exp(-abs(e)*42.)+c*exp(-abs(e)*9.)*.6+mix(c,d,.5+.5*sin(A*6.+t))*fa*.5*exp(-abs(e)*1.8)*(.35+.65*v.y))*k;
    ge=e;
  }else{// farce : trame de bande dessinée, les points grossissent jusqu'à former l'image
    mat2 M=mat2(.94,-.34,.34,.94);vec2 g=M*w*21.,C=floor(g)+.5,cu=(C*M)/21./A2;float L=length(g-C),e=q-(FD(dot(cu,vec2(.8,-.3))+.27,ray(cu*A2),cu)+(h(C)-.5)*.1*y);
    float p1=clamp((e+.3)*3.4,0.,.75),p2=clamp((e+.12)*3.,0.,.75),p3=clamp(e*2.6,0.,.76);vec3 K1=mix(d,c,step(.5,fract((C.x+C.y)*.5)));r=mix(SA(u),mix(SA(u),K1,.92),smoothstep(p1,p1-.05,L)*step(.001,p1)*k);
    r=mix(r,mix(vec3(1.),vec3(.12,.75,.95),step(.5,fract(C.x*.5))),smoothstep(p2,p2-.05,L)*step(.001,p2)*k);r=mix(r,SB(u),max(smoothstep(p3,p3-.04,L)*step(.001,p3),1.-k));
    ge=e;
  }
  // instable : l'autre moitié perd ses couleurs pendant que ça bloque
  if(j>0.){float l=smoothstep(.02,-.1,ge);r=mix(r,mix(r,vec3(gr(r)),.85)*.82,l*j);}
  // cassure figée sur le front : d'un côté le nouveau skin, de l'autre l'image abîmée (texture a)
  if(x>.5){r=mix(SA(u),SB(u),smoothstep(-.012,.012,ge));r+=c*exp(-abs(ge)*20.)*.5+vec3(1.,.86,.76)*exp(-abs(ge)*130.)*.85;}
  gl_FragColor=vec4(r,1.);}`));
  g.linkProgram(P);g.useProgram(P);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(P,0,'p');g.vertexAttribPointer(g.getAttribLocation(P,'p'),2,g.FLOAT,false,0,0);
  const U=n=>g.getUniformLocation(P,n),L={};for(const n of['a','b','t','q','m','z','k','c','s','d','y','j','x'])L[n]=U(n);const T=new Map(),tex=(im,s)=>{g.activeTexture(g.TEXTURE0+s);let o=T.get(im);if(!o){T.set(im,o=g.createTexture());g.bindTexture(g.TEXTURE_2D,o);g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,im);for(const[p,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,p,v)}else{g.bindTexture(g.TEXTURE_2D,o);if(im===el)g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,im)}};
  const f=(a,b,t,q,m,z,k,c2,d2,s,y=1,j=0,X=0)=>{g.uniform1f(L.x,X);g.uniform1f(L.y,y);g.uniform1f(L.j,j);g.uniform1f(L.s,s);g.uniform3f(L.d,d2[0]/255,d2[1]/255,d2[2]/255);tex(a,0);tex(b,1);g.uniform1i(L.a,0);g.uniform1i(L.b,1);g.uniform1f(L.t,t);g.uniform1f(L.q,q);g.uniform1f(L.m,m);g.uniform1f(L.z,z);g.uniform1f(L.k,k);g.uniform3f(L.c,c2[0]/255,c2[1]/255,c2[2]/255);g.drawArrays(g.TRIANGLES,0,3);return c};f.libere=()=>{T.forEach(o=>g.deleteTexture(o));T.clear()};return f}

// ---------- ce qui vole autour, selon l'élément ----------
function vole(x,t,E,a,rouge){if(a<=.01)return;const c=rouge?ROUGE:E.c,d=rouge?[255,120,90]:E.d,r=alea(61+E.i);x.save();
  const N=[110,120,70,60,90,80,80,90,70,150,40][E.i];
  for(let i=0;i<N;i++){const A=r(),B=r(),C=r(),D=r();let X,Y,al;
    if(E.i===1){X=(A*2100-60+Math.sin(t*(.4+C)+i)*60+t*24)%2040-60;Y=(B*1160+t*(50+C*110))%1160-40;al=.75;x.fillStyle=rgb(d,a*al*(.4+.6*D));x.beginPath();x.arc(X,Y,1.4+D*D*6,0,TAU);x.fill()}
    else if(E.i===2){X=(A*2200+t*(150+C*260))%2200-140;Y=(B*1250+t*(20+D*70)+Math.sin(t*(.8+C)+i)*70)%1250-80;const R=t*(1+C*2)+i,s=7+D*D*22;x.save();x.translate(X,Y);x.rotate(R);x.scale(1,.35+.65*Math.abs(Math.sin(t*(1.2+C)+i)));x.globalAlpha=a*.95;x.fillStyle=rgb(i%5<2?d.map(v=>v*.75|0):c.map(v=>v+(255-v)*.45*D|0));x.beginPath();x.moveTo(-s,0);x.quadraticCurveTo(0,-s*.85,s,0);x.quadraticCurveTo(0,s*.85,-s,0);x.fill();x.restore();x.globalAlpha=1}
    else if(E.i===3){const q=(t*(.12+C*.2)+D)%1;X=A*1920+Math.sin(t*(.5+C)+i)*80;Y=1130-q*1150;x.globalCompositeOperation='lighter';x.fillStyle=rgb(c,a*Math.sin(q*Math.PI)*.8);x.beginPath();x.arc(X,Y,1.2+D*3.2,0,TAU);x.fill()}
    else if(E.i===4){const q=(t*(.2+C*.5)+D)%1,s=3+((D*4)|0)*3;X=Math.round(A*160)*12;Y=Math.round((1100-q*1150)/12)*12;x.globalCompositeOperation='lighter';x.fillStyle=rgb(i%4?c:d,a*Math.sin(q*Math.PI)*(Math.sin(t*20+i)>-.5?.85:.2));x.fillRect(X,Y,s,s)}
    else if(E.i===5){const p=Math.sin(t*(1.5+C*3)+i*2)**6;X=A*1920;Y=B*1080;etoile(x,X,Y,(18+D*D*90)*p,i%2?c:d,a*p*.9);x.globalCompositeOperation='source-over'}
    else if(E.i===6){const q=(t*(.14+C*.3)+D)%1,R=2+D*D*13;X=A*1920+Math.sin(t*(1+C*2)+i)*22;Y=1130-q*1180;x.strokeStyle=rgb(d,a*Math.sin(q*Math.PI)*.75);x.lineWidth=1.6;x.beginPath();x.arc(X,Y,R,0,TAU);x.stroke();x.fillStyle=rgb(d,a*Math.sin(q*Math.PI)*.5);x.beginPath();x.arc(X-R*.35,Y-R*.35,R*.22+.5,0,TAU);x.fill()}
    else if(E.i===8){const q=(t*(.5+C*.9)+D)%1,L=20+D*50;X=A*2100-80+q*170;Y=B*1000+q*q*420-60;x.globalCompositeOperation='lighter';x.strokeStyle=rgb(i%3?c:d,a*(1-q)**2*.8);x.lineWidth=1.6+D;x.beginPath();x.moveTo(X,Y);x.lineTo(X-L*.4,Y-L*(.2+q));x.stroke()}
    else if(E.i===9){X=(A*1960+Math.sin(t*(.7+C)+i)*60);Y=(B*1250+t*(120+C*190))%1250-90;x.save();x.translate(X,Y);x.rotate(t*(1+C*3)+i);x.scale(1,Math.cos(t*(3+C*4)+i));x.globalAlpha=a*.95;x.fillStyle=rgb([c,d,[255,255,255],c][i%4]);x.fillRect(-9,-5,18,10);x.restore();x.globalAlpha=1}
    else if(E.i===10){const q=(t*(.3+C*.4)+D)%1,R=(14+D*60)*Math.sin(q*Math.PI);X=A*1920;Y=B*1080;x.strokeStyle=rgb([c,d,[60,200,245]][i%3],a*(1-q)*.9);x.lineWidth=5;for(let j=0;j<8;j++){const w=j/8*TAU+i;x.beginPath();x.moveTo(X+Math.cos(w)*R*.55,Y+Math.sin(w)*R*.55);x.lineTo(X+Math.cos(w)*R,Y+Math.sin(w)*R);x.stroke()}}
    else if(E.i===7){const q=(t*(.06+C*.16)+D)%1;X=A*1920+Math.sin(t*.5+i)*50;Y=1100-q*1130;x.globalCompositeOperation='lighter';x.fillStyle=rgb(i%3?c:d,a*Math.sin(q*Math.PI)*(.35+.65*Math.sin(t*3+i)**2));x.beginPath();x.arc(X,Y,1+D*D*5,0,TAU);x.fill()}}
  x.restore();if(E.i===0)braises(x,t,110,c,a)}
// machine : arcs électriques
function arcs(x,t,c,a){const s=Math.floor(t*7),r=alea(s*37+5);if(a<=.05||r()>.55)return;const v=1-(t*7-s),X0=r()*1920,Y0=r()*1080;let X=X0,Y=Y0;const A=r()*TAU,P=[[X,Y]];for(let i=0;i<11;i++){const b=A+(r()-.5)*2;X+=Math.cos(b)*46;Y+=Math.sin(b)*46;P.push([X,Y])}x.globalCompositeOperation='lighter';for(const[l,k]of[[13,.2],[5,.5],[1.8,1]]){x.lineWidth=l;x.strokeStyle=k===1?`rgba(240,255,255,${v*a})`:rgb(c,k*v*a);x.beginPath();P.forEach((p,i)=>x[i?'lineTo':'moveTo'](...p));x.stroke()}x.globalCompositeOperation='source-over'}
// ---------- déroulé ---------- d départ, a fin du passage, h coup de forge, g blocage, b instable posée
const EM={nor:{d:.7,a:3.9,h:3.95,fin:4.7},shy:{d:.7,a:3.9,h:3.95,fin:4.7},leg:{d:1.9,a:4.2,h:4.3,fin:5.15}};
// sc.met = comment garder la surprise. A : départs partagés (sc.dep : 0 bandes, 1 étoile, 2 diagonale ; sc.hes : fausse hésitation) ; B : ça casse après ; C : ça casse là où le front s'arrête
function T(sc){if(sc.T)return sc.T;const N=EM.nor;let f=EM[sc.k];if(sc.met==='A'&&(sc.k==='nor'||sc.k==='ins')){const h=sc.hes?.62:0;f=sc.k==='nor'?{d:.6,g:2.7,s:2.7+h,a:3.9+h,h:3.95+h,fin:4.7+h}:{d:.6,g:2.7,a:3.9,b:3.95,h:3.95,fin:4.75}}
  else if(sc.k==='ins'){if(sc.met==='B')f={...N,b:4.95,fin:5.85};else{let g=N.d;while(natif(sc,g)<EL[sc.el].j)g+=.01;f={...N,g,b:g+1.2,h:g+1.2,fin:g+2}}}return sc.T=f}
const finDe=sc=>T(sc).fin,eclairC=(c,k=.75)=>c.map(v=>v+(255-v)*k|0).join();
const plein=(x,im,z,cx=960,cy=430)=>{const w=1920*z,h=1080*z;x.drawImage(im,cx*(1-z),cy*(1-z),w,h)};
// avancée du front à l'instant t
const natif=(sc,t)=>{const l=sc.k==='leg',f=l?EM.leg:EM.nor,u=lin(f.d,f.a,t);return -.4+(EL[sc.el].q+.4+(l?.25:0))*(l?out(u):u*u*(3-2*u)*.45+u*.55)+Math.max(0,t-f.a)*1.6};
const tremble=g=>g>0?(Math.sin(g*39)*.012+Math.sin(g*23)*.012)*Math.min(1,g*8)-.05*Math.exp(-(g-.3)*(g-.3)*60):0;
function avance(sc,t){const f=T(sc);if(sc.met==='A'&&(sc.k==='nor'||sc.k==='ins')){const u=lin(f.d,f.g,t),q=-.4+.9*(1-(1-u)**1.7);if(sc.k==='ins'||t<f.s)return q+tremble(t-f.g)-(t>f.g+.45?.05*Math.exp(-(t-f.g-.72)*(t-f.g-.72)*60):0);return q+1.05*lin(f.s,f.a,t)**1.45+Math.max(0,t-f.a)*1.6}
  if(sc.k==='ins'&&sc.met==='C'&&t>=f.g)return EL[sc.el].j+(t<f.b?tremble(t-f.g):0);return natif(sc,t)}
// le bond : l'image recule un instant, jaillit vers nous, puis retombe en rebondissant
const recul=u=>u<0?.05*sm(-.26,-.03,u):0,saut=u=>u<0?0:Math.min(1,u/.045)*Math.exp(-u*4.6)*(.58+.42*Math.cos(u*17));
const ta=nv(960,540),tb=nv(960,540);{const x=tb.getContext('2d'),g=x.createRadialGradient(480,215,40,480,215,330);g.addColorStop(0,'#000');g.addColorStop(.45,'rgba(0,0,0,.92)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,960,540)}
function bondit(x,im,z,u,f){const a=saut(u),s=z*(1-recul(u)+.15*a*f);plein(x,im,s);if(a>.01){// le personnage, au centre, vient plus près que le décor
    const y=ta.getContext('2d');y.globalCompositeOperation='source-over';y.clearRect(0,0,960,540);y.drawImage(im,0,0,960,540);y.globalCompositeOperation='destination-in';y.drawImage(tb,0,0);x.globalAlpha=Math.min(1,a*4);plein(x,ta,s*(1+.13*a*f));x.globalAlpha=1;
    if(u<.2){x.globalCompositeOperation='lighter';for(let i=1;i<4;i++){x.globalAlpha=.16*(1-u/.2);plein(x,im,s*(1+i*.05*f))}x.globalAlpha=1;x.globalCompositeOperation='source-over'}}}
// traits de vitesse sur les bords
function traits(x,u,c){if(u<0||u>.4)return;const r=alea(77),a=(1-u/.4)**1.5;x.globalCompositeOperation='lighter';x.fillStyle=rgb(c.map(v=>v+(255-v)*.6|0),.5*a);for(let i=0;i<54;i++){const A=r()*TAU,R=620+r()*380+u*900,L=260+r()*520,w=.004+r()*.009,C=Math.cos(A),S=Math.sin(A);x.beginPath();x.moveTo(960+C*R,430+S*R*.72);x.lineTo(960+Math.cos(A-w)*(R+L),430+Math.sin(A-w)*(R+L)*.72);x.lineTo(960+Math.cos(A+w)*(R+L),430+Math.sin(A+w)*(R+L)*.72);x.fill()}x.globalCompositeOperation='source-over'}
const melange=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
function image(x,sc,t){const u0=x.canvas.width/1920;x.setTransform(u0,0,0,u0,0,0);x.globalAlpha=1;x.globalCompositeOperation='source-over';x.fillStyle='#060912';x.fillRect(0,0,1920,1080);
  const f=T(sc),E=EL[sc.el],k=sc.k,B=sc.met==='B',ab=sc.met==='A'&&(k==='nor'||k==='ins'),H=B&&k==='ins'&&t>=f.b-.05?f.b:f.h,z=1.12-.1*sm(0,f.fin+1,t),q=avance(sc,t),Z=1.055,force=k==='leg'?1.35:k==='ins'&&(!B||H===f.b)?.7:1;
  const casse=k==='ins'&&t>=(B?f.b:f.g+.3),fini=k==='ins'&&t>=f.b,g=t-(f.g||0),pi=k==='ins'&&!B?sm(f.g+.28,f.g+.6,t):0,rate=k==='ins'&&(fini||!B);
  x.save();secoue(x,t,k==='leg'?[[f.d,18],[H,26]]:k==='ins'?(B?[[f.h,16],[f.b,22]]:[[f.g,8],[f.g+.3,8],[f.g+.72,10],[H,18]]):f.g?[[f.g,8],...(sc.hes?[[f.g+.3,7]]:[]),[H,16]]:[[H,16]],SEC);
  const cc=melange(E.c,ROUGE,pi),dd=melange(E.d,[255,150,120],pi);let im;
  const abime=()=>{const y=el.getContext('2d');if(sc.e!==2&&CASSE){y.setTransform(1,0,0,1,0,0);y.globalAlpha=1;y.globalCompositeOperation='source-over';y.drawImage(CASSE(sc.ap,t-f.g,fini?Math.min(1,(t-f.b)/(sc.e===1?.5:.12)):1,E.i,sc.e===1?0:1,{av:sc.av,mode:sc.e===1?1:3,c:E.c,d:E.d}),0,0,1280,720);return el}if(sc.met==='C'&&sc.e===2){y.setTransform(1,0,0,1,0,0);y.globalAlpha=1;y.globalCompositeOperation='source-over';y.drawImage(carte(sc.ap,1280,720),0,0);y.globalCompositeOperation='saturation';y.fillStyle='#808080';y.fillRect(0,0,1280,720);y.globalCompositeOperation='source-over';y.fillStyle='rgba(8,6,14,.3)';y.fillRect(0,0,1280,720)}else effet(y,sc.ap,null,t,sc.e);return el};
  const bl=casse&&!fini&&((g>.62&&g<.7)||(g>.92&&g<1));
  if(!GL)im=fini?abime():q>.5?sc.ap:sc.av;
  else if(sc.met==='C'&&k==='ins'&&(fini||bl)&&sc.e===2)im=GL(abime(),sc.ap,fini?f.b+(t-f.b)*.12:t,q,0,z,1,ROUGE,[255,150,120],E.i,1,0,1);
  else if(fini||bl)im=abime();
  else if(t>=f.a+.8&&(k!=='ins'||B))im=null;
  else im=GL(sc.av,sc.ap,t,q,k==='leg'?1:ab?[4,3,2][sc.dep]:0,z,k==='ins'&&!B?1:1-sm(f.a-.1,f.a+.8,t),cc,dd,E.i,ab?1-.9*sm(f.d+.5,f.g,t)*(1-sm(f.s||99,(f.s||99)+.45,t)):1,pi);
  // après le passage, on garde le même cadrage que le shader pour éviter tout saut
  if(!im){const s=1-recul(t-H),w=1920*z*Z*s,h=1080*z*Z*s;x.drawImage(sc.ap,960-960*Z*s-(w-1920*Z*s)*.5,430-430*Z*s-(h-1080*Z*s)*.38,w,h)}else bondit(x,im,Z,t-H,force);
  if(k==='leg'&&t<f.d){const u=lin(.4,f.d,t);x.fillStyle=`rgba(3,5,12,${.78*u})`;x.fillRect(-60,-60,2040,1200);const r=alea(23);x.globalCompositeOperation='lighter';for(let i=0;i<110;i++){const a=r()*TAU,R=500+r()*900,p=lin(r()*.6,1,u),d=R*(1-p*p);if(p<=0||p>=1)continue;x.fillStyle=rgb(i%2?E.c:E.d,.8*p);x.beginPath();x.arc(960+Math.cos(a+p)*d,440+Math.sin(a+p)*d*.7,2+r()*3,0,TAU);x.fill()}x.globalCompositeOperation='source-over';etoile(x,960,440,120+520*u*u,E.c,u)}
  vole(x,t,E,rate&&t>f.g+.3?.6:sm(.5,1.8,t)*(1-.6*sm(f.a,f.a+1.4,t)),pi>.5||(B&&fini));if(E.i===4)arcs(x,t,cc,casse&&!B?1:sm(.7,1.4,t)*(1-sm(f.a,f.a+.5,t)));
  if(k==='shy'&&t>f.a){const u=((t-f.a)%3.8)/2.6;if(u<1){const X=-900+u*3700,g=x.createLinearGradient(X-420,-160,X+420,160);[[0,'rgba(255,230,170,0)'],[.35,'rgba(255,225,160,.38)'],[.5,'rgba(255,140,200,.3)'],[.65,'rgba(140,220,255,.28)'],[1,'rgba(140,220,255,0)']].forEach(s=>g.addColorStop(...s));x.globalCompositeOperation='screen';x.fillStyle=g;x.fillRect(-60,-60,2040,1200);x.globalCompositeOperation='source-over'}}
  if(k==='leg'&&t>=f.d){const u=t-f.d;gerbe(x,960,440,u,200,2300,E.c,500,29);rayons(x,960,440,1500,OR,.5*sm(.4,1.2,u)*(1-.72*sm(2,3.6,u)),t,18)}
  if(t>=H)traits(x,t-H,rate?ROUGE:k==='shy'?ORANGE:k==='leg'?OR:E.c);
  const v=sm(f.fin-.6,f.fin+.1,t),gd=x.createLinearGradient(0,560,0,1080);gd.addColorStop(0,'rgba(4,6,14,0)');gd.addColorStop(.62,`rgba(4,6,14,${.78*v})`);gd.addColorStop(1,`rgba(4,6,14,${.94*v})`);x.fillStyle=gd;x.fillRect(-60,540,2040,600);
  if(k==='leg'){const u=lin(H-.32,H,t);if(u>0){const s=1.32-.32*u*u*u+.03*saut(t-H);x.save();x.globalAlpha=u;x.translate(960,540);x.scale(s,s);x.drawImage(FR.big,-960,-540);x.restore();etoile(x,960,1000,520,OR,t>=H?Math.exp(-(t-H)*2.6):0);if(t>H+1.2){const e=(t-H-1.2)%4.5;etoile(x,947.05,979.264,155.4,[150,190,255],.85*sm(0,.25,e)*(1-sm(.25,.9,e)))}}}
  x.restore();
  if(k==='leg'&&t>=f.d)eclair(x,.7*Math.exp(-(t-f.d)*6),eclairC(E.c));if(casse&&!B)for(const d of[.3,.72])if(g>=d)eclair(x,.2*Math.exp(-(g-d)*11),'255,90,70');
  if(t>=H)eclair(x,(rate?.34:.38)*Math.exp(-(t-H)*(rate?10:13)),rate?'255,120,96':eclairC(E.c,.8))}

// ---------- sons : bruitages déjà dans le jeu (snd/), plus souffles et basses de synthèse ----------
let AC=null,OUT=null,RUN=null,BUF={};
// le jeu prête son contexte audio, sa sortie « effets » et ses bruitages déjà décodés
function sons(ac,out,buf){BUF=buf||{};if(!ac||!out)return void(AC=null);if(AC===ac)return;AC=ac;const l=AC.createDynamicsCompressor();l.threshold.value=-8;l.ratio.value=8;OUT=AC.createGain();OUT.gain.value=.72;OUT.connect(l).connect(out)}
const coupe=()=>{if(RUN&&AC){const r=RUN;RUN=null;r.gain.setTargetAtTime(0,AC.currentTime,.06);setTimeout(()=>r.disconnect(),500)}};
const T_=T;
function partition(sc){coupe();if(!AC)return;let g0=RUN=AC.createGain();g0.connect(OUT);const sortie=g0,gE=AC.createGain();gE.connect(sortie);const T=AC.currentTime+.02;
  const S=(n,t,{off=0,dur=9,rate=1,vol=1,lp=0,fi=0,fo=.12,loop}={})=>{if(!BUF[n])return;const s=AC.createBufferSource(),g=AC.createGain();s.buffer=BUF[n];s.playbackRate.value=rate;s.loop=!!loop;let o=s;if(lp){const f=AC.createBiquadFilter();f.type='lowpass';f.frequency.value=lp;o=s.connect(f)}o.connect(g).connect(g0);const d=loop?dur:Math.min(dur,(BUF[n].duration-off)/rate);g.gain.setValueAtTime(fi?0:vol,T+t);if(fi)g.gain.linearRampToValueAtTime(vol,T+t+fi);g.gain.setValueAtTime(vol,T+t+Math.max(fi,d-fo));g.gain.linearRampToValueAtTime(0,T+t+d);s.start(T+t,off);s.stop(T+t+d+.02)};
  const boum=(t,f,v,d=.7)=>{const o=AC.createOscillator(),g=AC.createGain();o.frequency.setValueAtTime(f,T+t);o.frequency.exponentialRampToValueAtTime(f*.36,T+t+d*.7);g.gain.setValueAtTime(.0001,T+t);g.gain.exponentialRampToValueAtTime(v,T+t+.012);g.gain.exponentialRampToValueAtTime(.0001,T+t+d);o.connect(g).connect(g0);o.start(T+t);o.stop(T+t+d+.05)};
  const souffle=(t,d,a,b,v,pic=.6,q=.8)=>{const n=AC.createBufferSource(),B=AC.createBuffer(1,AC.sampleRate*d|0,AC.sampleRate),x=B.getChannelData(0);for(let i=0;i<x.length;i++)x[i]=Math.random()*2-1;n.buffer=B;const f=AC.createBiquadFilter(),g=AC.createGain();f.type='bandpass';f.Q.value=q;f.frequency.setValueAtTime(a,T+t);f.frequency.exponentialRampToValueAtTime(b,T+t+d);g.gain.setValueAtTime(.0001,T+t);g.gain.exponentialRampToValueAtTime(v,T+t+d*pic);g.gain.exponentialRampToValueAtTime(.0001,T+t+d);n.connect(f).connect(g).connect(g0);n.start(T+t)};
  // dérapage : hachures de son sourdes, sans aigus agressifs
  const gres=(t,d,v=.3)=>{const n=AC.createBufferSource(),B=AC.createBuffer(1,AC.sampleRate*d|0,AC.sampleRate),x=B.getChannelData(0),r=AC.sampleRate;let on=0,h=0;for(let i=0;i<x.length;i++){if(!(i%(r*.028|0))){on=Math.random()<.52?.4+Math.random()*.6:0}if(!(i%9))h=Math.random()*2-1;x[i]=h*on}n.buffer=B;const f=AC.createBiquadFilter(),g=AC.createGain();f.type='lowpass';f.frequency.value=1500;g.gain.setValueAtTime(v,T+t);g.gain.linearRampToValueAtTime(0,T+t+d);n.connect(f).connect(g).connect(g0);n.start(T+t)};
  const coup=(t,r,v)=>{S('forge',t,{off:.635,rate:r,vol:v,fo:.4});boum(t,110*r,.5*v)};
  // l'arrivée : « Enclume » du shiny (choc à 1,1 s dans le fichier) pour les grands moments
  const choc=(t,v)=>{S('shiny',t,{off:1.07,vol:v,fo:1.2})};
  // nappe : souffle filtré qui tient, avec une ondulation
  const nappe=(t,d,f0,v,{q=.7,type='lowpass',lfo=0,am=0,fi=.5,fo=.7}={})=>{const n=AC.createBufferSource(),B=AC.createBuffer(1,AC.sampleRate*2,AC.sampleRate),x=B.getChannelData(0);for(let i=0;i<x.length;i++)x[i]=Math.random()*2-1;n.buffer=B;n.loop=true;const f=AC.createBiquadFilter(),g=AC.createGain();f.type=type;f.Q.value=q;f.frequency.value=f0;if(lfo){const o=AC.createOscillator(),k=AC.createGain();o.frequency.value=lfo;k.gain.value=f0*am;o.connect(k).connect(f.frequency);o.start(T+t);o.stop(T+t+d)}g.gain.setValueAtTime(0,T+t);g.gain.linearRampToValueAtTime(v,T+t+fi);g.gain.setValueAtTime(v,T+t+Math.max(fi,d-fo));g.gain.linearRampToValueAtTime(0,T+t+d);n.connect(f).connect(g).connect(g0);n.start(T+t);n.stop(T+t+d+.05)};
  const ton=(t,d,f0,v,type='sine',lp=900,f1=f0)=>{const o=AC.createOscillator(),f=AC.createBiquadFilter(),g=AC.createGain();o.type=type;o.frequency.setValueAtTime(f0,T+t);o.frequency.linearRampToValueAtTime(f1,T+t+d);f.type='lowpass';f.frequency.value=lp;g.gain.setValueAtTime(.0001,T+t);g.gain.linearRampToValueAtTime(v,T+t+d*.4);g.gain.linearRampToValueAtTime(.0001,T+t+d);o.connect(f).connect(g).connect(g0);o.start(T+t);o.stop(T+t+d+.02)};
  // craquements : petits chocs sourds semés de plus en plus serrés
  const craque=(t,d,n,f0,v)=>{for(let i=0;i<n;i++){const u=t+d*Math.pow((i+Math.random())/n,.75);souffle(u,.05+Math.random()*.06,f0*(.7+Math.random()*.9),f0*.5,v*(.5+Math.random()*.5),.08,2.2)}};
  // bois : frottement irrégulier (à-coups de plus en plus serrés) qui fait résonner une branche creuse
  const bois=(t,d,v)=>{const R=AC.sampleRate,B=AC.createBuffer(1,R*(d+.25)|0,R),x=B.getChannelData(0),n=AC.createBufferSource(),f=AC.createBiquadFilter(),f2=AC.createBiquadFilter(),g=AC.createGain(),g2=AC.createGain();let p=.01;while(p<d){const u=p/d,a=Math.sin(Math.PI*u)**.6*(.5+Math.random()*.5),i0=p*R|0;for(let i=0;i<R*.006;i++)if(i0+i<x.length)x[i0+i]+=(Math.random()*2-1)*a*Math.exp(-i/(R*.0014));p+=(.034-.02*u)*(.55+Math.random()*.9)}for(let k=0;k<3;k++){const i0=(d*(.55+Math.random()*.42))*R|0;for(let i=0;i<R*.02;i++)if(i0+i<x.length)x[i0+i]+=(Math.random()*2-1)*1.6*Math.exp(-i/(R*.003))}
    n.buffer=B;f.type=f2.type='bandpass';f.frequency.setValueAtTime(330,T+t);f.frequency.linearRampToValueAtTime(520,T+t+d);f.Q.value=5;f2.frequency.value=1150;f2.Q.value=3;g.gain.value=v*4.2;g2.gain.value=v*1.5;n.connect(f).connect(g).connect(g0);n.connect(f2).connect(g2).connect(g0);n.start(T+t)};
  // confettis : un pop sec, puis le papier qui retombe
  const pop=(t,v)=>{boum(t,330,.34*v,.09);souffle(t,.09,2600,900,.42*v,.06,.6);for(let q=0;q<7;q++)souffle(t+.07+Math.random()*.4,.05,3800+Math.random()*2200,2600,.03*v,.3,1.5)};
  // crécelle : claquements de bois de plus en plus serrés
  const crecelle=(t,d,v)=>{const R=AC.sampleRate,B=AC.createBuffer(1,R*(d+.05)|0,R),x=B.getChannelData(0),n=AC.createBufferSource(),f=AC.createBiquadFilter(),g=AC.createGain();let p=0;while(p<d){const u=p/d,i0=p*R|0,a=(.25+.75*u)*(.6+.4*Math.sin(p*9));for(let i=0;i<R*.012;i++)if(i0+i<x.length)x[i0+i]+=(Math.random()*2-1)*a*Math.exp(-i/(R*.0022));p+=.072-.038*u+Math.random()*.008}n.buffer=B;f.type='bandpass';f.frequency.value=1700;f.Q.value=1.6;g.gain.value=v;n.connect(f).connect(g).connect(g0);n.start(T+t)};
  // petite foule qui monte : « ooouuuais », dix voix décalées à travers deux formants
  const foule=(t,d,v)=>{const m=AC.createGain();m.gain.setValueAtTime(.0001,T+t);m.gain.exponentialRampToValueAtTime(v*.25,T+t+d*.45);m.gain.exponentialRampToValueAtTime(v,T+t+d*.9);m.gain.linearRampToValueAtTime(.0001,T+t+d+.55);for(const[a,b,Q,k]of[[420,700,4,1],[900,1900,5,.6],[2600,2900,5,.2]]){const f=AC.createBiquadFilter(),g=AC.createGain();f.type='bandpass';f.Q.value=Q;f.frequency.setValueAtTime(a,T+t);f.frequency.linearRampToValueAtTime(b,T+t+d);g.gain.value=k;m.connect(f).connect(g).connect(g0)}
    for(let i=0;i<10;i++){const o=AC.createOscillator(),g=AC.createGain(),l=AC.createOscillator(),lg=AC.createGain(),h=(i<4?120:210)+Math.random()*150;o.type='sawtooth';o.frequency.setValueAtTime(h,T+t);o.frequency.linearRampToValueAtTime(h*(1.35+Math.random()*.4),T+t+d*.92);o.frequency.linearRampToValueAtTime(h*1.1,T+t+d+.5);l.frequency.value=4.5+Math.random()*2.5;lg.gain.value=h*.018;l.connect(lg).connect(o.frequency);g.gain.value=.12;o.connect(g).connect(m);const s=T+t+Math.random()*.25;o.start(s);l.start(s);o.stop(T+t+d+.6);l.stop(T+t+d+.6)}};
  const f=T_(sc),k=sc.k,F0=finDe(sc),i=EL[sc.el].i,A=f.d-.2,P=f.a-A,rate=k==='ins'&&sc.met!=='B',ab=sc.met==='A'&&(k==='nor'||k==='ins');if(rate){gE.gain.setValueAtTime(1,T+f.g+.28);gE.gain.linearRampToValueAtTime(0,T+f.g+.55)}g0=gE;
  if(i===0){S('feu',.3,{loop:1,dur:P+2,vol:1.6,fi:1.2,fo:1.6});souffle(A,P,170,1300,.32,.8)}
  if(i===1){craque(A,P,46,1500,.34);nappe(A,P+.3,520,.1,{type:'bandpass',q:3,lfo:.5,am:.3});boum(A+.2,130,.25,.4);boum(A+P*.5,115,.3,.4)}
  if(i===2){// une seule longue bourrasque, le feuillage dedans, et le bois qui travaille du début à la fin
    nappe(A,P+.9,330,.62,{lfo:.23,am:.2,fi:P*.6,fo:1});nappe(A+.1,P+.8,900,.075,{type:'bandpass',q:.8,lfo:.31,am:.2,fi:P*.65,fo:.9});
    for(let q=0;q<46;q++){const g=(Math.random()+Math.random()*.8)/1.8;souffle(A+.15+g*P,.08+Math.random()*.1,3000+Math.random()*1500,1900,.05*(.3+g*.8)*(.5+Math.random()),.3,1.1)}
    if(sc.bois)bois(A+.1,P-.05,.36)}
  if(i===3){nappe(A,P+.8,190,.62,{lfo:.7,am:.4,fi:1.2});ton(A,P+.4,62,.42,'triangle',260,41);souffle(A,P*.6,900,110,.3,.7);for(const d of[.35,.6,1.35,1.6])if(d<P)boum(A+d,58,.42,.32)}
  if(i===4){ton(A,P+.2,55,.13,'sawtooth',420,110);for(let q=0;q<P-.1;q+=.115)if(Math.random()<.75)gres(A+q,.05,.13+Math.random()*.1);souffle(A,P,300,1900,.16,.85,2)}
  if(i===5){nappe(A,P+1,1100,.07,{type:'bandpass',q:5,lfo:.35,am:.4,fi:1});[196,294,392,587].forEach((h,j)=>ton(A+j*.35,P+.8-j*.3,h,.055,'sine',1400,h*1.02));souffle(A,P,240,1200,.2,.85)}
  if(i===6){// la marée : une vague gonfle, déferle, se retire en sifflant, puis la suivante, plus forte
    for(const[d,l,v]of[[-.1,1.6,.6],[1.35,Math.max(1,P-1.2),1]]){if(d>P)continue;const m=l*.62;nappe(A+d,l+.5,260,.62*v,{lfo:.35,am:.35,fi:m,fo:.6});souffle(A+d,l,220,1500,.3*v,.72,.5);souffle(A+d+m*.9,1.3,3200,900,.13*v,.18,.4)}boum(A+P*.86,52,.45,.9)}
  if(i===7){souffle(A-.1,P+.55,170,1900,.62,.84,.4);nappe(A,P+.8,240,.36,{fi:P*.75,fo:.8});nappe(A+.3,P+.3,4600,.02,{type:'bandpass',q:.7,fi:P*.8,fo:.5})}
  if(i===8&&ab){souffle(A,P,600,2500,.17,.8,1.3);for(const[d,h]of[[.5,1.4],[1.7,1.55]])S('forge',A+d,{off:.635,rate:h,vol:.26,dur:.5,fo:.35});ton(A,P,70,.14,'triangle',300,92)}else if(i===8){let p=-1;for(let j=0;j<6;j++){const cible=j*.16+.02;let u=f.d;while(u<f.a&&avance(sc,u)<cible)u+=.01;if(u-p<.12||u>=(rate?f.g:f.a)-.05)continue;p=u;souffle(u-.1,.2,900,3000,.17,.6,1.4);S('forge',u+.05,{off:.635,rate:1.45+j*.07,vol:.3,dur:.5,fo:.35})}ton(A,P,70,.14,'triangle',300,92)}
  if(i===9){for(let j=0,u=A+.1,g=.3;u<A+P-.05;j++,u+=g,g=Math.max(.075,g*.88))boum(u,92,.16+.3*(u-A)/P,.16);nappe(A,P+.9,950,.12,{type:'bandpass',q:.9,lfo:5,am:.12,fi:P*.85,fo:.8});souffle(A,P,240,1300,.2,.9)}
  if(i===10){foule(A+.25,P-.3,.5);crecelle(A+.1,P-.1,.5);for(const[d,v]of[[.1,.6],[1,.65],[1.65,.75],[2.15,.8],[2.5,.9],[2.75,.95],[2.95,1]])if(d<P)pop(A+d,v)}
  g0=sortie;if(k==='leg'){souffle(.3,1.6,140,1500,.24,.95);boum(f.d,85,.9,1.2);souffle(f.d,2,1800,260,.26,.08)}
  const abime=(t,d)=>{if(sc.e===0)gres(t,d,.34);else if(sc.e===1)craque(t,d,30,700,.5);else{gres(t,.13,.24);gres(t+.36,.14,.26);ton(t,d,58,.3,'triangle',240,44)}},sourd=t=>{boum(t,72,.85);S('forge',t,{off:.635,rate:.55,vol:1,lp:1100,fo:.5})};
  // le même coup sourd quand ça bute : on ne sait pas encore si ça passe
  if(f.g){boum(f.g,88,.42,.35);if(rate||sc.hes)boum(f.g+.3,88,.36,.3)}
  if(rate){abime(f.g+.3,.8);boum(f.g+.72,88,.42,.35)}else if(f.s){boum(f.s,120,.4,.5);souffle(f.s-.02,f.h-f.s,500,2400,.2,.8)}
  if(rate)sourd(f.h);else{souffle(f.h-.36,.38,300,2000,.2,.9);choc(f.h,k==='leg'?1:k==='shy'?.95:.8);boum(f.h,k==='leg'?80:95,.85,1);souffle(f.h,1.3,2400,400,.2,.05)}
  if(k==='ins'&&!rate){sourd(f.b);abime(f.b+.03,.8)}}

// ---------- ce que le jeu utilise ----------
let pr=null;const pret=()=>pr||(pr=prepare().catch(e=>{pr=null;throw e}));
// image d'un champion à l'évolution instable : e 0 glitchée (surmené), 1 brisée (bouclier), 2 inachevée (délaissé) ; ap skin porté, av skin d'avant, el élément
function abimee(x,ap,av,el,e,t){const W=x.canvas.width,H=x.canvas.height,E=EL[el]||EL.lumiere;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.globalCompositeOperation='source-over';
  if(e!==2&&CASSE)x.drawImage(CASSE(ap,t,1,E.i,e===1?0:1,{av,mode:e===1?1:3,c:E.c,d:E.d}),0,0,W,H);else effet(x,ap,ap,t,e,{})}
const libere=()=>{for(const k in IMG)delete IMG[k];M.clear();GL&&GL.libere();CASSE&&CASSE.libere()};
return{pret,charge,image,finDe,T,partition,sons,coupe,abimee,libere,EL,vole,plein,frame,calme:v=>{SEC=v?0:1},gl:()=>!!GL};
})();
