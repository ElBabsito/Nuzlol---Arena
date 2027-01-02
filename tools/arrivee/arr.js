/* MAQUETTE (02/01/2027), pas dans le jeu : trois arrivées d'évolution à la place de la brume. window.__arr = 'A' (éclipse), 'B' (cœur de la montagne), 'C' (ascension).
   arrivee(change) remplace passe(change, 1) ; rien ici ne dépend du genre d'évolution (normale, instable, Légende) ni de l'élément. Repère 1920 x 1080. */
const ARV=(()=>{
const TAU=Math.PI*2,cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),li=(a,b,t)=>cl((t-a)/(b-a)),sm=(a,b,t)=>{const u=li(a,b,t);return u*u*(3-2*u)},mix=(a,b,u)=>a+(b-a)*u,nv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const alea=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
/* le champion à contre-jour : formes sombres, lisières et lumières en or */
function contre(im,bleu){const w=960,h=540,c=nv(w,h),x=c.getContext('2d',{willReadFrequently:true});x.filter='blur(1.2px)';x.drawImage(im,0,0,w,h);const D=x.getImageData(0,0,w,h);x.filter='blur(5px)';x.drawImage(im,0,0,w,h);const B=x.getImageData(0,0,w,h).data,d=D.data,L=new Float32Array(w*h);for(let i=0;i<w*h;i++)L[i]=(B[i*4]*.3+B[i*4+1]*.55+B[i*4+2]*.15)/255;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const k=j*w+i,a=L[k-(i>3?4:0)]||0,b=L[k+(i<w-4?4:0)]||0,e=L[k-(j>3?4*w:0)]||0,f=L[k+(j<h-4?4*w:0)]||0,g=Math.min(1,Math.hypot(b-a,f-e)*2.6),l=(d[k*4]*.3+d[k*4+1]*.55+d[k*4+2]*.15)/255,v=Math.min(1.25,Math.pow(l,2)*.95+g*.62*(.25+l));if(bleu){d[k*4]=7+175*Math.pow(v,1.7);d[k*4+1]=11+205*Math.pow(v,1.2);d[k*4+2]=26+232*Math.pow(v,.86)}else{d[k*4]=8+250*v;d[k*4+1]=8+188*Math.pow(v,1.25);d[k*4+2]=14+104*Math.pow(v,1.9)}d[k*4+3]=255}
  x.filter='none';x.putImageData(D,0,0);return c}
/* couronne solaire : rayons irréguliers autour du disque (rayon 1 = 200 px dans une image de 1024) */
function couronne(s){const N=768,c=nv(N,N),x=c.getContext('2d'),I=x.createImageData(N,N),r=alea(s),P=[...Array(9)].map((_,k)=>[2+k*2+(r()*2|0),r()*TAU,1/(1+k*.55)]),P2=[...Array(7)].map((_,k)=>[23+k*9,r()*TAU,1/(1+k*.4)]);
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){const X=(i-N/2)/150,Y=(j-N/2)/150,q=Math.hypot(X,Y),a=Math.atan2(Y,X);let n=0,m=0;for(const[f,p,w]of P)n+=Math.sin(a*f+p)*w;for(const[f,p,w]of P2)m+=Math.sin(a*f+p+q*.6)*w;n=.5+n*.17;m=.5+m*.16;const u=q-1;let v;if(u<0)v=Math.exp(u*26);else v=(.62*Math.exp(-u*9)+.55*Math.exp(-u*(1.9+4.2*(1-cl(n))))*(.55+.6*cl(m)))*cl((2.5-q)/.9);v=cl(v);const k=4*(j*N+i);I.data[k]=255;I.data[k+1]=150+95*Math.pow(v,.8);I.data[k+2]=50+175*Math.pow(v,1.5);I.data[k+3]=255*Math.pow(v,1.05)}
  x.putImageData(I,0,0);return c}
/* braise : la même couronne en or sombre, pour s'allumer et s'éteindre sans passer par le gris */
const braise=c=>{const d=nv(c.width,c.height),x=d.getContext('2d');x.drawImage(c,0,0);x.globalCompositeOperation='source-in';x.fillStyle='rgb(205,104,22)';x.fillRect(0,0,c.width,c.height);return d};
let CO=null;const cour=()=>{if(!CO){const a=couronne(7),b=couronne(31);CO=[a,b,braise(a),braise(b)]}return CO};
const corona=(x,t,k,I,f=1)=>{const C=cour(),bat=.9+.07*Math.sin(t*9)+.05*Math.sin(t*15.3);for(const[i,r,z]of[[0,t*.11,1],[1,-t*.08,.6]]){x.save();x.rotate(r);const w=k*(1+.04*Math.sin(t*3+i));for(const[c,a]of[[C[i],Math.pow(I,2.6)],[C[i+2],Math.sqrt(I)*(1-.55*I)]]){x.globalAlpha=cl(a*bat*z*f);x.drawImage(c,-w,-w,w*2,w*2)}x.restore()}x.globalAlpha=1};
const lueur=(x,X,Y,r,c,a)=>{if(a<=.003||r<=0)return;const g=x.createRadialGradient(X,Y,0,X,Y,r);[[0,1],[.15,.66],[.38,.25],[.7,.05],[1,0]].forEach(([p,v])=>g.addColorStop(p,`rgba(${c},${v})`));x.globalAlpha=cl(a);x.fillStyle=g;x.fillRect(X-r,Y-r,r*2,r*2);x.globalAlpha=1};
const BL='90,150,255',BC='205,226,255',OR='255,196,96',OC='255,236,186',NO='3,5,11';
/* ombre qui se resserre : trou de rayon R */
const ombre=(x,X,Y,R,dur,a)=>{const e=2600;if(a<=0)return;x.globalAlpha=a;if(R<2){x.fillStyle=`rgb(${NO})`;x.fillRect(-e,-e,e*3,e*3);x.globalAlpha=1;return}const g=x.createRadialGradient(X,Y,0,X,Y,R*1.25),p=q=>cl(q/1.25);g.addColorStop(0,`rgba(${NO},0)`);g.addColorStop(p(dur),`rgba(${NO},0)`);g.addColorStop(p((1+dur)/2),`rgba(${NO},.5)`);g.addColorStop(p(1),`rgba(${NO},.95)`);g.addColorStop(1,`rgb(${NO})`);x.fillStyle=g;x.fillRect(-e,-e,e*3,e*3);x.globalAlpha=1};
const TP=nv(960,540);/* le champion dans un halo rond */
function champ(x,S,z,a,R,cy,f=.55,add){if(a<=.004)return;const y=TP.getContext('2d'),K=1.055*1.12*z,w=960*K,h=540*K;y.globalCompositeOperation='source-over';y.globalAlpha=1;y.clearRect(0,0,960,540);y.drawImage(S.ct,480-480*1.055*z-(w-960*1.055*z)*.5,215-215*1.055*z-(h-540*1.055*z)*.38,w,h);if(R){const g=y.createRadialGradient(480,cy/2,0,480,cy/2,R/2);g.addColorStop(0,'#000');g.addColorStop(f,'rgba(0,0,0,.9)');g.addColorStop(1,'rgba(0,0,0,0)');y.globalCompositeOperation='destination-in';y.fillStyle=g;y.fillRect(0,0,960,540)}x.globalAlpha=cl(a);if(add)x.globalCompositeOperation='lighter';x.drawImage(TP,0,0,1920,1080);x.globalCompositeOperation='source-over';x.globalAlpha=1}
/* poussière d'or ; saut(t) = hauteur gagnée */
const PO=(()=>{const r=alea(5);return[...Array(190)].map(()=>({x:r(),y:r(),z:.35+r()*r()*1.9,p:r()*TAU,v:r()}))})();
const poudre=(x,t,a,mont,ctr=0,c1=OR,c2=OC)=>{if(a<=.01)return;x.globalCompositeOperation='lighter';for(const p of PO){let X=p.x*2200-140+Math.sin(t*1.3+p.p)*16*p.z,Y=1120-((1-p.y)*1240+mont*p.z*(.55+p.v*.9))%1240;if(ctr){const e=ctr*ctr*(.7+.3*p.v);X=mix(X,960,e);Y=mix(Y,470,e)}const s=p.z*2.1;lueur(x,X,Y,s*5.5,c1,a*(.35+.35*Math.sin(t*6+p.p)));x.globalAlpha=a*.9;x.fillStyle=`rgb(${c2})`;x.beginPath();x.arc(X,Y,s*.72,0,TAU);x.fill()}x.globalAlpha=1;x.globalCompositeOperation='source-over'};

/* ---------- A : l'éclipse ---------- */
const A={T:2.95,coup:[],cam:(t)=>[1+.10*sm(0,1,t),0],draw(x,t,S){const cy=450,R=t<1.05?mix(1500,300,1-Math.pow(1-li(0,1.05,t),2.3)):t<2.05?mix(300,345,sm(1.05,2.05,t)):345*(1-Math.pow(li(2.05,2.5,t),1.7)),I=sm(.55,1.05,t)*(1-sm(2.46,2.52,t));
  ombre(x,960,cy,R,.72,sm(0,.35,t));
  const v=sm(.62,1.1,t);if(v>0&&R>2){x.save();x.beginPath();x.arc(960,cy,R*1.02,0,TAU);x.clip();x.globalAlpha=v;x.fillStyle='#090A10';x.fillRect(0,0,1920,1080);x.globalAlpha=1;lueur(x,960,cy+40,R*1.25,'190,110,30',.22*v);const u=li(.7,2.5,t),b=sm(.8,1.45,t);champ(x,S,.62+.2*u+.05*u*u,b,0,cy);champ(x,S,.62+.2*u+.05*u*u,b*.75,0,cy,0,1);/* le bord du disque reste sombre */const g=x.createRadialGradient(960,cy,R*.55,960,cy,R*1.02);g.addColorStop(0,`rgba(${NO},0)`);g.addColorStop(1,`rgba(${NO},.82)`);x.fillStyle=g;x.fillRect(0,0,1920,1080);x.restore()}
  if(I>0){x.globalCompositeOperation='lighter';const k=(Math.max(R,3)/150)*384,f=1+.45*sm(2.05,2.45,t);x.save();x.translate(960,cy);corona(x,t,k,I,f);x.restore();lueur(x,960,cy,R*2.9+80,'200,120,40',.34*I*f);
    const e=sm(2.28,2.46,t)*(1-sm(2.47,2.56,t));if(e>0){lueur(x,960,cy,520*e,'255,150,50',e);lueur(x,960,cy,210*e,OC,e*e);x.globalAlpha=e;const g=x.createLinearGradient(160,0,1760,0);g.addColorStop(0,'rgba(255,210,120,0)');g.addColorStop(.5,'rgba(255,226,160,1)');g.addColorStop(1,'rgba(255,150,40,0)');x.fillStyle=g;x.fillRect(160,cy-2.5,1600,5);x.globalAlpha=1}x.globalCompositeOperation='source-over'}
  poudre(x,t,.55*sm(.6,1.1,t)*(1-sm(2.2,2.45,t)),t*50,sm(1.9,2.45,t))},
 fin(x,u,S){/* la lumière revient d'un coup et découvre l'évolution */const R=30+2300*Math.pow(u,1.5),a=1-sm(.55,1,u);ombre(x,960,450,R,.6,a<1?a:1);x.globalCompositeOperation='lighter';x.save();x.translate(960,450);corona(x,u*2,R/150*384,cl((1-u)*1.25));x.restore();lueur(x,960,450,700+900*u,OR,.75*Math.pow(1-u,2));x.globalCompositeOperation='source-over';x.globalAlpha=1},F:.85};

/* ---------- B : le cœur de la montagne ---------- */
const BT=[.15,.98,1.6,2.05,2.36,2.58],dub=(b,i)=>i<4?b+.19-.02*i:0,puls=(t,k=8)=>{let s=0;BT.forEach((b,i)=>{if(t>=b)s+=Math.min(1,(t-b)/.035)*Math.exp(-(t-b)*k);const d=dub(b,i);if(d&&t>=d)s+=.5*Math.min(1,(t-d)/.035)*Math.exp(-(t-d)*(k+2))});return Math.min(1.25,s)};
const pas=t=>{let n=0;BT.forEach(b=>n+=1-Math.exp(-Math.max(0,t-b)*11));return n};
const B={T:3.1,coup:BT,cam:t=>[1+.035*pas(t)+.045*puls(t),0],draw(x,t,S){const n=pas(t),p=puls(t),cy=470,fin=sm(2.66,2.84,t),R=[1750,1000,720,620,560,500,430],i=Math.min(5,n|0),r=mix(R[i],R[i+1],n-i)*(1+.1*p);
  const v=sm(1.6,1.65,t);ombre(x,960,cy,r,.35,cl(.3+n*.3));x.fillStyle=`rgba(${NO},${cl(.1*n-.18*p*(n<3?1:0),0,.6)})`;x.fillRect(-2600,-2600,7000,7000);
  if(v>0){x.fillStyle=`rgba(${NO},${v})`;x.fillRect(-2600,-2600,7000,7000);const a=(.13+.95*Math.min(1,p*1.15))*v;x.globalCompositeOperation='lighter';lueur(x,960,cy+60,r*1.5,'170,95,25',.5*a);x.globalCompositeOperation='source-over';champ(x,S,.86+.03*(n-2)+.045*p,a,r*1.35,cy,.4,1)}
  x.globalCompositeOperation='lighter';lueur(x,960,cy+70,(300+70*n)*(1+.5*p),OR,(.1+.085*n)*p*(v?.55:1));x.globalCompositeOperation='source-over';
  let m=0;BT.forEach((b,i)=>{if(t>b)m+=(105+i*22)*(1-Math.exp(-(t-b)*6))});poudre(x,t,sm(.1,.35,t)*(.35+.65*Math.min(1,p*1.3)),m+t*12);
  if(fin>0){x.fillStyle=`rgba(${NO},${fin})`;x.fillRect(-2600,-2600,7000,7000)}},
 fin(x,u){const q=1-sm(0,.55,u);x.fillStyle=`rgba(${NO},${q})`;x.fillRect(-2600,-2600,7000,7000);x.globalCompositeOperation='lighter';lueur(x,960,470,500+1500*u,OR,.95*Math.pow(1-u,2)*Math.min(1,u*9));x.globalCompositeOperation='source-over';poudre(x,u,1-u,900*u)},F:.7};

/* ---------- C : l'ascension ---------- */
const ET=(()=>{const r=alea(91);return[...Array(260)].map(()=>[r()*2100-90,r()*980,.5+r()*r()*2.1,r()*TAU])})(),NU=(()=>{const r=alea(12);return[...Array(64)].map((_,i)=>({x:r()*2500-290,y:r(),k:.5+r(),z:.5+r()*1.3,s:i%3,q:r()*TAU}))})(),TR=(()=>{const r=alea(44);return[...Array(48)].map(()=>[r()*1920,r(),.5+r()*1.6,120+r()*420])})();
const C={T:3.1,coup:[],cam:t=>{const u=li(0,.95,t);return[1+.12*u*u,Math.pow(u,2.4)*.75]},draw(x,t,S){const sp=voySp(),P=1.62,ch=t<P?Math.pow(t/P,2.2)*5.2:5.2+(1-Math.exp(-(t-P)*3.2))*.75,d=sm(.3,.9,t),hors=sm(P-.2,P+.5,t);
  /* ciel au-dessus de la mer de nuages */
  if(t>P-.3){const g=x.createLinearGradient(0,0,0,1080);g.addColorStop(0,'#050815');g.addColorStop(.5,'#0E1833');g.addColorStop(.78,'#27406E');g.addColorStop(1,'#6E93C4');x.fillStyle=g;x.fillRect(-900,-900,3720,2880);const w=t-P,z=1+.05*w,y0=(1-Math.exp(-w*3))*70-70;x.globalCompositeOperation='lighter';for(const[X,Y,s,p]of ET){const a=(.45+.45*Math.sin(t*3.2+p))*cl(1.15-Y/900);if(a<=.02)continue;x.globalAlpha=a;x.fillStyle='#DCE6FF';x.beginPath();x.arc(960+(X-960)*z,Y*z+y0,s,0,TAU);x.fill();if(s>2)lueur(x,960+(X-960)*z,Y*z+y0,s*7,'190,210,255',a*.5)}
    lueur(x,960,620+y0*-.5,1150,'70,130,235',.6*sm(P,P+.55,t));lueur(x,960,560,560,'150,195,255',.4*sm(P,P+.6,t));x.globalAlpha=1;x.globalCompositeOperation='source-over'}
  const u=sm(P+.05,P+.6,t),q=sm(2.62,3.1,t);if(u>0){champ(x,S,.9+.03*li(P,2.7,t)+.07*q,u,mix(640,2300,q),455,.42);champ(x,S,.9+.03*li(P,2.7,t)+.07*q,u*.35*(1-q),640,455,.3,1)}
  /* mer de nuages : bouffées bleutées à dessus doré */
  if(t>P-.3){const bas=mix(-250,0,1-Math.exp(-Math.max(0,t-P)*2.6))-0;NU.forEach((n,i)=>{const Y=850+n.y*330+34*Math.sin(n.x*.0042+1)-bas*(1.1-n.y*.2)-250+(1-q)*0+250*(1-Math.exp(-Math.max(0,t-P)*2.6))*.12+q*420*n.z,w=250*n.k*n.z;x.globalAlpha=.8*sm(P-.3,P,t);x.drawImage(sp[n.s],n.x+Math.sin(t*.4+n.q)*26-w,Y-w*.45,w*2,w*1.1)});x.globalAlpha=1;x.globalCompositeOperation='soft-light';const g=x.createLinearGradient(0,690,0,1080);g.addColorStop(0,'rgba(150,200,255,0)');g.addColorStop(.3,`rgba(150,200,255,${.75*(1-q)})`);g.addColorStop(1,'rgba(30,40,80,.5)');x.fillStyle=g;x.fillRect(-900,690,3720,800);x.globalCompositeOperation='source-over'}
  /* la montée : nappes et traits qui défilent vers le bas */
  const a=d*(1-hors);if(a>.005){x.globalAlpha=Math.min(1,d*1.1)*(1-hors);const g=x.createLinearGradient(0,0,0,1080),c=sm(.9,P,t);g.addColorStop(0,`rgb(${mix(70,150,c)|0},${mix(82,158,c)|0},${mix(104,176,c)|0})`);g.addColorStop(1,`rgb(${mix(52,92,c)|0},${mix(62,102,c)|0},${mix(82,124,c)|0})`);x.fillStyle=g;x.fillRect(-900,-900,3720,2880)}
  const b=sm(.02,.5,t)*(1-sm(P-.05,P+.55,t));if(b>.01){NU.forEach(n=>{const Y=((n.y*2+ch*n.z*1.25)%2)*1000-460,w=430*n.k*n.z,h=w*(1+1.9*sm(.3,1.2,t)*(1-hors));x.globalAlpha=b*.85;x.drawImage(sp[n.s],n.x-w,Y-h*.6+hors*700*n.z,w*2,h*1.3)});const v=sm(.25,1.1,t)*(1-sm(P-.1,P+.25,t));x.globalCompositeOperation='lighter';for(const[X,y,z,L]of TR){const Y=((y*2+ch*z*2.1)%2)*900-400,l=L*v*1.3,g=x.createLinearGradient(0,Y,0,Y+l+1);g.addColorStop(0,'rgba(220,230,250,0)');g.addColorStop(.7,`rgba(225,234,250,${.2*v})`);g.addColorStop(1,'rgba(220,230,250,0)');x.globalAlpha=1;x.fillStyle=g;x.fillRect(X,Y,1.5+z*1.6,l+1)}x.globalCompositeOperation='source-over'}
  const e=Math.exp(-Math.pow((t-P-.06)/.12,2));if(e>.01){x.globalCompositeOperation='lighter';lueur(x,960,520,1500,BC,.5*e);x.globalCompositeOperation='source-over'}x.globalAlpha=1;
  poudre(x,t,.55*sm(P+.2,P+.7,t),t*40,0,BL,BC)},
 fin(x,u,S,t){/* le filtre bleu se dissout : on retrouve l'image normale */const a=1-sm(.05,.95,u);champ(x,S,1,a,0,455);x.globalCompositeOperation='lighter';lueur(x,960,470,1300,BL,.28*(1-u)*Math.min(1,u*5));x.globalCompositeOperation='source-over';poudre(x,C.T+u*C.F,.55,(C.T+u*C.F)*40,0,BL,BC)},
 /* l'image normale attend le clic, quelques poussières d'étoiles passent ; n = temps depuis le clic */
 attend(x,t,n){poudre(x,C.T+C.F+t,.55*(1-sm(0,.5,n)),(C.T+C.F+t)*40+300*n*n,0,BL,BC)},F:1.05};
const M={A,B,C};
async function charge(u){const i=new Image;i.src=u;await i.decode();return i}
/* change() est appelé quand l'écran est couvert ; l'arrivée attend que l'évolution (ou l'arbre) soit affichée, puis la découvre */
function joue(mode,src,change){if(VOY.on)return change();VOY.on=1;const m=M[mode],cv=nv(1600,Math.round(1600*innerHeight/innerWidth)),x=cv.getContext('2d'),bd=$('ovBody');cv.id='voy';cv.style.zIndex=45;let S=null,t=0,l=performance.now(),ph=0,u=0,w=0,q=0,nn=0;cv.style.pointerEvents='none';voySp();cour();
  Promise.all([charge(src),loadEvo(),loadLin()]).then(([i])=>S={im:i,ct:contre(i,mode==='C')}).catch(()=>S={ct:nv(960,540)});
  const e=Math.min(cv.width/1920,cv.height/1080),cadre=()=>{x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.globalCompositeOperation='source-over';x.clearRect(0,0,cv.width,cv.height);x.setTransform(e,0,0,e,(cv.width-1920*e)/2,(cv.height-1080*e)/2)};
  const go=()=>{const n=performance.now(),dt=Math.min(40,n-l)/1000;l=n;if(!S)return requestAnimationFrame(go);if(!cv.isConnected){document.body.append(cv);LG('arr-'+mode,0);t=-dt}t+=dt;
    if(!ph){if(!$('ov').hidden){const[z,y]=m.cam(Math.min(t,m.T));bd.style.transformOrigin='50% 46%';bd.style.transform=`translateY(${(y*innerHeight).toFixed(1)}px) scale(${z.toFixed(4)})`}cadre();m.draw(x,Math.min(t,m.T),S);if(t>=m.T){ph=1;bd.style.transform=bd.style.transformOrigin='';VOY.mu=1;try{change()}finally{VOY.mu=0}}}
    else if(ph===1){w+=dt;cadre();m.draw(x,m.T,S);const c=document.querySelector('.est .ecv');if(c&&(c.width>300)||w>4)ph=2}
    else{u+=dt/m.F;if(u>=1){VOY.on=0;q+=dt;if(!m.attend||!GA){cv.remove();return}if(GA.n)nn+=dt;if(nn>.55){GA=null;cv.remove();return}cadre();m.attend(x,q,nn)}else{cadre();m.fin(x,u,S)}}requestAnimationFrame(go)};requestAnimationFrame(go)}
/* la porte : « Mordekaiser évolue », puis « Continuer » lance l'évolution */
let GA=null;
function porte(st,o,lance){const e=st.querySelector('.ein'),cv=st.querySelector('.ecv');GA={n:0};const g=document.createElement('div');g.className='evpG';st.insertBefore(g,e);
  e.innerHTML=`<div class="efin nor evpE"><h2 class="tn"><span>${esc(dn(o.c))}</span></h2><p class="tp">évolue</p></div><button class="ecta evpB" id="arGo">Continuer</button>`;
  const b=$('arGo');b.onclick=()=>{b.onclick=null;SFX.tap();GA&&(GA.n=1);st.classList.add('evpP');lance();setTimeout(()=>{e.innerHTML='';g.remove();st.classList.remove('evpP')},320)}}
const css=document.createElement('style');css.textContent=`.evpG{position:absolute;left:0;right:0;bottom:0;height:48%;background:linear-gradient(rgba(4,6,14,0),rgba(4,6,14,.78) 62%,rgba(4,6,14,.94));animation:evpI .7s 1s both;pointer-events:none}.evpE{animation:evpI .7s 1.1s both!important}.evpE *{animation:none!important;opacity:1!important}.evpB{animation:evpI .5s 1.7s both!important}@keyframes evpI{from{opacity:0}to{opacity:1}}.evpP .evpG,.evpP .ein{opacity:0;transition:opacity .3s}`;document.head.append(css);
return{M,joue,charge,contre,cour,porte}})();
window.ARV=ARV;
