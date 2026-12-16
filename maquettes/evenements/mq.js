(()=>{
const sv=(d,extra='')=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" ${extra}>${d}</svg>`;
window.MQI={
 sanc:sv('<path d="M3 8.5L12 3.5l9 5z"/><path d="M5.5 8.5V17M18.5 8.5V17M10 17v-4.5h4V17M3.5 19.5h17"/>'),
 defi:sv('<path d="M4 4l11 11M20 4L9 15M13.5 17.5l4-4M10.5 17.5l-4-4M16 16l3.5 3.5M8 16l-3.5 3.5"/>'),
 surp:'<b>?</b>',
};
window.MQB={
 bouclier:['Bouclier','La prochaine défaite n\'envoie pas au cimetière.',sv('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M12 7v10"/>')],
 relance:['Relance','+1 relance à la prochaine capture.',sv('<path d="M20 11a8 8 0 1 0-2.4 5.7"/><path d="M20 4v7h-7"/>')],
 grace:['Grâce de capture','Round de capture perdu : tu choisis quand même une recrue.',sv('<path d="M12 21s-7-4.4-7-10.2A4 4 0 0 1 12 8a4 4 0 0 1 7 2.8C19 16.6 12 21 12 21z"/><path d="M12 3v2M5 4l1.2 1.6M19 4l-1.2 1.6"/>')],
 choix:['Large choix','4 champions à la prochaine capture.',sv('<rect x="3" y="6" width="7" height="10" rx="1.5"/><rect x="14" y="6" width="7" height="10" rx="1.5"/><path d="M6.5 19.5h11"/><path d="M12 3v2"/>')],
 stratege:['Stratège','Choisis le build de ta prochaine game.',sv('<circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>')],
 etendard:['Étendard','Prochaine victoire : compte double pour les paliers.',sv('<path d="M6 21V3"/><path d="M6 4h12l-3 4 3 4H6"/>')],
 recon:['Réconciliation','Un champion délaissé ne boude plus.',sv('<path d="M3 12l4-4 4 3 3-2 4 4"/><path d="M3 12l5 5c1 1 2.4 1 3.4 0L21 8"/>')],
};
// cycle : 3k+1 (k>=1) surprise possible ; 3k+2 sanctuaire (k pair) / défi (k impair) ; 3k capture
window.MQev=i=>{if(i%3===2)return (Math.floor(i/3)%2===0)?'sanc':'defi';if(i%3===1&&i>1&&(window.MQsurp==='all'||[4,10,13,19,25,28,34,40,43,46].includes(i)))return 'surp';return ''};
const css=`
.evm{position:absolute;z-index:2;width:24px;height:24px;margin:-12px 0 0 -12px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#0B111C;border:1.5px solid var(--gold);color:var(--gold2);pointer-events:none;box-shadow:0 0 8px rgba(200,168,90,.35)}
.evm svg{width:15px;height:15px}.evm b{font:700 14px Cinzel,serif;line-height:1}
.evm.surp{border-style:dashed;border-color:#8FB3E0;color:#BFD6F2;box-shadow:0 0 8px rgba(143,179,224,.35)}
.evm.defi{border-color:#E0675E;color:#F0A39C;box-shadow:0 0 8px rgba(224,103,94,.35)}
.evm.evbig{width:30px;height:30px;margin:-15px 0 0 -15px}.evm.evbig svg{width:19px;height:19px}
/* réserve A : colonne sous les boutons */
.bresA{position:fixed;z-index:5;right:max(12px,env(safe-area-inset-right));top:calc(env(safe-area-inset-top) + 74px);display:flex;flex-direction:column;gap:8px}
.bk{position:relative;width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:rgba(20,27,42,.92);border:1.5px solid var(--gold);color:var(--gold2);box-shadow:0 0 10px rgba(200,168,90,.3)}
.bk svg{width:21px;height:21px}.bk i{position:absolute;right:-4px;bottom:-4px;min-width:18px;height:18px;border-radius:9px;background:var(--gold);color:#1A1406;font:800 11px Inter,sans-serif;font-style:normal;display:flex;align-items:center;justify-content:center;border:2px solid #0B111C}
/* réserve B : barre en bas */
.bresB{position:fixed;z-index:5;left:50%;transform:translateX(-50%);bottom:calc(env(safe-area-inset-bottom) + 14px);display:flex;gap:6px;padding:6px 8px;border-radius:24px;background:rgba(20,27,42,.92);border:1px solid var(--line)}
.bresB .bc{display:flex;align-items:center;gap:5px;padding:4px 10px 4px 6px;border-radius:16px;border:1px solid rgba(200,168,90,.6);color:var(--gold2);font:600 12px Inter,sans-serif;white-space:nowrap}
.bresB .bc svg{width:17px;height:17px}
/* sanctuaire A : trois offrandes */
.sanc h2{font-size:24px}.sanc .stag{display:flex;align-items:center;gap:8px;color:var(--gold);font:600 12px Inter,sans-serif;letter-spacing:.14em;text-transform:uppercase}.sanc .stag svg{width:18px;height:18px}
.ofr{display:flex;align-items:center;gap:14px;width:100%;padding:12px 14px;min-height:0;text-align:left;background:linear-gradient(#1E2638,#141B2A);color:var(--ink);border:1.5px solid rgba(200,168,90,.5);border-radius:12px}
.ofr .oi{flex:none;width:50px;height:50px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:1.5px solid var(--gold);color:var(--gold2);background:radial-gradient(circle,rgba(200,168,90,.18),rgba(200,168,90,0) 70%)}
.ofr .oi svg{width:27px;height:27px}.ofr b{display:block;font:700 16px Cinzel,serif;color:var(--gold2)}.ofr span.od{display:block;font-size:13px;color:var(--mute);line-height:1.35}
.ofr.on{background:linear-gradient(#3A3018,#1E2638);border:2px solid var(--gold2);box-shadow:0 0 18px rgba(230,203,134,.4)}.ofr.on .oi{background:var(--gold);color:#1A1406}
/* sanctuaire B : autel */
.alt{position:relative;width:100%;height:150px;margin:2px 0 0}
.alt .stone{position:absolute;left:8%;right:8%;bottom:6px;height:44px;border-radius:6px 6px 2px 2px;background:linear-gradient(#3B3A3F,#24232A);border-top:2px solid #6B5A2C}
.alt .glow{position:absolute;left:50%;bottom:30px;width:260px;height:120px;margin-left:-130px;background:radial-gradient(closest-side,rgba(230,203,134,.25),rgba(230,203,134,0));}
.alt .md{position:absolute;bottom:40px;width:74px;height:74px;margin-left:-37px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:2px solid var(--gold);background:#141B2A;color:var(--gold2);padding:0;min-height:0;transition:transform .2s}
.alt .md svg{width:36px;height:36px}.alt .md.on{transform:translateY(-12px) scale(1.12);background:var(--gold);color:#1A1406;box-shadow:0 0 26px rgba(230,203,134,.7)}
.altn{font:700 20px Cinzel,serif;color:var(--gold2);margin:4px 0 0}.altd{color:var(--mute);font-size:14px;margin:0;min-height:40px}
`;
addEventListener('DOMContentLoaded',()=>{const st=document.createElement('style');st.textContent=css;document.head.appendChild(st)});
window.MQres=(v,keys)=>{document.querySelectorAll('.bresA,.bresB').forEach(e=>e.remove());const d=document.createElement('div');
 if(v==='A'){d.className='bresA';d.innerHTML=keys.map(([k,n])=>`<span class="bk">${MQB[k][2]}${n>1?`<i>${n}</i>`:''}</span>`).join('')}
 else{d.className='bresB';d.innerHTML=keys.map(([k,n])=>`<span class="bc">${MQB[k][2]}${MQB[k][0]}${n>1?' ×'+n:''}</span>`).join('')}
 document.body.appendChild(d)};
window.MQcur=k=>{const c=document.getElementById('cur');if(!c)return;const s=document.createElement('span');s.className="evm evbig "+k;s.innerHTML=MQI[k];s.style.left=`calc(${c.style.left} + 24px)`;s.style.top=(parseFloat(c.style.top)-24)+'px';c.after(s)};
window.MQsanc=(v,keys,sel)=>{const ov=document.getElementById('ov'),B=document.getElementById('ovBody');ov.className='ov mid';B.className='box sanc';
 const tag=`<span class="stag">${MQI.sanc}Sanctuaire · game 5</span>`;
 if(v==='A'){B.innerHTML=`${tag}<h2>Choisis une offrande</h2>${keys.map((k,i)=>`<button class="ofr ${i===sel?'on':''}"><span class="oi">${MQB[k][2]}</span><span><b>${MQB[k][0]}</b><span class="od">${MQB[k][1]}</span></span></button>`).join('')}<button class="big" style="width:100%;margin-top:4px">Prendre</button>`}
 else{const xs=[20,50,80];B.innerHTML=`${tag}<h2>L'autel</h2><div class="alt"><span class="glow"></span><span class="stone"></span>${keys.map((k,i)=>`<button class="md ${i===sel?'on':''}" style="left:${xs[i]}%">${MQB[k][2]}</button>`).join('')}</div><p class="altn">${MQB[keys[sel]][0]}</p><p class="altd">${MQB[keys[sel]][1]}</p><button class="big" style="width:100%">Prendre</button>`}
 ov.hidden=false};
})();
(()=>{
const sv=(d)=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
window.MQS={
 voyageur:['Le voyageur','Il propose d\'échanger un champion de ta cordée contre un des siens.',sv('<circle cx="12" cy="4.5" r="2"/><path d="M12 7.5l-2 6 3 2.5 1 5M10 13.5L8 21M12.5 9.5l3 2.5M18 3v18"/>')],
 mentor:['Le mentor','Le champion joué cette game gagne +1 victoire de palier.',sv('<path d="M3 5.5c3-1.5 6-1.5 9 .5 3-2 6-2 9-.5V19c-3-1.5-6-1.5-9 .5-3-2-6-2-9-.5z"/><path d="M12 6v13.5"/><path d="M16.5 2.5l.7 1.5 1.6.2-1.2 1.1.3 1.6-1.4-.8-1.4.8.3-1.6-1.2-1.1 1.6-.2z"/>')],
 brouillard:['Le brouillard','Ton champion est tiré au hasard. Victoire : +1 relance.',sv('<path d="M4 9h11a3 3 0 1 0-2.8-4M3 13h17M5 17h12M8 21h9"/>')],
};
const css=`
.sv{--sb:#8FB3E0;--sb2:#BFD6F2}
.stagS{display:flex;align-items:center;gap:8px;color:var(--sb2);font:600 12px Inter,sans-serif;letter-spacing:.14em;text-transform:uppercase}.stagS svg{width:18px;height:18px}
.box.sv{border-color:#8FB3E0;box-shadow:0 0 30px rgba(143,179,224,.18)}
.sbig{width:92px;height:92px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:2px solid #8FB3E0;color:#BFD6F2;background:radial-gradient(circle,rgba(143,179,224,.22),rgba(143,179,224,0) 70%);animation:sPop .5s ease-out}
.sbig svg{width:48px;height:48px}@keyframes sPop{from{transform:scale(.6);opacity:0}}
.sdesc{color:var(--ink);font-size:15px;margin:0}
.band{display:flex;align-items:center;gap:10px;width:100%;padding:8px 12px;border-radius:12px;border:1.5px solid #8FB3E0;background:rgba(143,179,224,.1);text-align:left}
.band .bi{flex:none;width:36px;height:36px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:1.5px solid #8FB3E0;color:#BFD6F2}.band .bi svg{width:22px;height:22px}
.band b{display:block;font:700 14px Cinzel,serif;color:#BFD6F2}.band span.bd{display:block;font-size:12.5px;color:var(--mute);line-height:1.3}
.pk.fog{opacity:.28;filter:blur(.6px) grayscale(.6)}
.pk.drawn .med{box-shadow:0 0 0 3px #8FB3E0,0 0 18px rgba(143,179,224,.8)!important}
.vteam{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}.vteam .pk{width:68px}
.vteam .pk.out .med{box-shadow:0 0 0 3px #E0675E,0 0 14px rgba(224,103,94,.7)}
.vsum{display:flex;align-items:center;justify-content:center;gap:12px;font-size:13px;color:var(--mute)}
.vsum .med{width:58px;height:58px;border-width:2px}.vsum .arr{color:#BFD6F2;font-size:22px}
`;
addEventListener('DOMContentLoaded',()=>{const st=document.createElement('style');st.textContent=css;document.head.appendChild(st)});
const box=(cls,html)=>{const ov=document.getElementById('ov'),B=document.getElementById('ovBody');ov.className='ov mid';B.className='box '+cls;B.innerHTML=html;ov.hidden=false};
window.MQreveal=(k,g)=>box('sv',`<span class="stagS">? Événement · game ${g}</span><span class="sbig">${MQS[k][2]}</span><h2>${MQS[k][0]}</h2><p class="sdesc">${MQS[k][1]}</p><button class="big" style="width:100%">Continuer</button>`);
window.MQband=(k)=>{const b=document.createElement('div');b.className='band';b.innerHTML=`<span class="bi">${MQS[k][2]}</span><span><b>${MQS[k][0]}</b><span class="bd">${MQS[k][1]}</span></span>`;document.getElementById('ovBody').prepend(b)};
window.MQfog=(c)=>{document.querySelectorAll('#ovBody .pk').forEach(p=>{p.classList.toggle('fog',p.dataset.c!==c);p.classList.toggle('drawn',p.dataset.c===c);p.setAttribute('aria-pressed',p.dataset.c===c)})};
const IM=id=>`<img src="img/${id}.webp" alt="">`,NM=id=>id;
window.MQvoy2=(team,inn,out)=>box('sv',`<span class="stagS">? Le voyageur</span><h2>Qui part avec lui ?</h2><div class="vsum"><span class="med">${IM(inn)}</span><span class="arr">⇄</span><span class="med" style="opacity:${out?1:.3}">${out?IM(out):''}</span></div><div class="vteam">${team.map(c=>`<button class="pk ${c===out?'out':''}" data-c="${c}"><span class="med">${IM(c)}</span><span class="pn">${NM(c)}</span></button>`).join('')}</div><div class="row2" style="width:100%"><button class="ghost">Refuser</button><button class="big">Échanger</button></div>`);
})();
(()=>{
const css=`
.box.dv{border-color:#E0675E;box-shadow:0 0 30px rgba(224,103,94,.16)}
.stagD{display:flex;align-items:center;gap:8px;color:#F0A39C;font:600 12px Inter,sans-serif;letter-spacing:.14em;text-transform:uppercase}.stagD svg{width:18px;height:18px}
.dfo{display:flex;flex-direction:column;gap:8px;width:100%;padding:12px 14px;min-height:0;text-align:left;background:linear-gradient(#1E2638,#141B2A);color:var(--ink);border:1.5px solid rgba(224,103,94,.45);border-radius:12px}
.dfo.on{border:2px solid #F0A39C;background:linear-gradient(#3A1E1E,#1E2638);box-shadow:0 0 18px rgba(224,103,94,.35)}
.dfo .dh{display:flex;align-items:center;gap:12px}.dfo .dh .med{width:52px;height:52px;border-width:2px;flex:none}
.dfo .dice{width:52px;height:52px;flex:none;border-radius:12px;border:1.5px solid #F0A39C;color:#F0A39C;display:flex;align-items:center;justify-content:center}.dfo .dice svg{width:30px;height:30px}
.dfo .lv{font:700 11px Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#F0A39C}.dfo .lv.f{color:#9FD3A8}
.dfo b{display:block;font:600 15px Inter,sans-serif;color:var(--ink);line-height:1.25}
.dfo .stake{display:flex;gap:8px;font:600 12.5px Inter,sans-serif}
.dfo .stake span{display:flex;align-items:center;gap:5px;padding:3px 9px 3px 6px;border-radius:12px}.dfo .stake svg{width:15px;height:15px}
.st-w{color:#9FD3A8;border:1px solid rgba(159,211,168,.5)}.st-l{color:#F0A39C;border:1px solid rgba(240,163,156,.5)}
.bandD{border-color:#E0675E;background:rgba(224,103,94,.09)}.bandD .bi{border-color:#E0675E;color:#F0A39C}.bandD b{color:#F0A39C}
.pk.lockd .med{box-shadow:0 0 0 3px #E0675E,0 0 16px rgba(224,103,94,.7)!important}
.bk.neg{border-color:#E0675E;color:#F0A39C;box-shadow:0 0 10px rgba(224,103,94,.45)}.bk.neg i{background:#E0675E;color:#fff;min-width:24px;right:-8px}
.dres{width:92px;height:92px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:2px solid currentColor;animation:sPop .5s ease-out}.dres svg{width:46px;height:46px}
.dgain{font:700 22px Cinzel,serif}
`;
addEventListener('DOMContentLoaded',()=>{const st=document.createElement('style');st.textContent=css;document.head.appendChild(st)});
const IM=id=>`<img src="img/${id}.webp" alt="">`;
const D6=`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"><rect x="3.5" y="3.5" width="17" height="17" rx="3.5"/><circle cx="8.5" cy="8.5" r="1.3" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.3" fill="currentColor"/><circle cx="12" cy="12" r="1.3" fill="currentColor"/><circle cx="15.5" cy="8.5" r="1.3" fill="currentColor"/><circle cx="8.5" cy="15.5" r="1.3" fill="currentColor"/></svg>`;
const stake=(k)=>`<span class="stake"><span class="st-w">Victoire&nbsp;+1 ${MQB[k][2]}</span><span class="st-l">Défaite&nbsp;−1 ${MQB[k][2]}</span></span>`;
window.MQdefi=(sel,g)=>{const ov=document.getElementById('ov'),B=document.getElementById('ovBody');ov.className='ov mid';B.className='box dv';
 B.innerHTML=`<span class="stagD">${MQI.defi}Défi · game ${g}</span><h2>Relève un défi</h2>
 <button class="dfo ${sel===0?'on':''}"><span class="dh"><span class="med">${IM('Lux')}</span><span><span class="lv f">Facile</span><b>Joue Lux, ta championne la moins jouée</b></span></span>${stake('relance')}</button>
 <button class="dfo ${sel===1?'on':''}"><span class="dh"><span class="dice">${D6}</span><span><span class="lv">Difficile</span><b>Joue avec un build tiré au sort (Enclume possible)</b></span></span>${stake('bouclier')}</button>
 <div class="row2" style="width:100%"><button class="ghost">Refuser</button><button class="big">Relever</button></div>`;ov.hidden=false};
window.MQbandD=(txt)=>{const b=document.createElement('div');b.className='band bandD';b.innerHTML=`<span class="bi">${MQI.defi}</span><span><b>Défi facile</b><span class="bd">${txt}</span></span>`;document.getElementById('ovBody').prepend(b)};
window.MQlock=(c)=>{document.querySelectorAll('#ovBody .pk').forEach(p=>{p.classList.toggle('fog',p.dataset.c!==c);p.classList.toggle('lockd',p.dataset.c===c);p.setAttribute('aria-pressed',p.dataset.c===c)})};
window.MQdres=(ok)=>{const ov=document.getElementById('ov'),B=document.getElementById('ovBody');ov.className='ov mid';B.className='box dv';
 B.innerHTML=ok?`<span class="stagD">${MQI.defi}Défi facile</span><span class="dres" style="color:#9FD3A8">${MQB.relance[2]}</span><h2>Défi réussi</h2><p class="dgain" style="color:#9FD3A8">+1 relance</p><button class="big" style="width:100%">Super</button>`
 :`<span class="stagD">${MQI.defi}Défi facile</span><span class="dres" style="color:#F0A39C">${MQB.relance[2]}</span><h2>Défi échoué</h2><p class="dgain" style="color:#F0A39C">−1 relance</p><p class="sdesc" style="color:var(--mute);font-size:14px">Tu es à −1 : ta prochaine relance gagnée servira à rembourser.</p><button class="big" style="width:100%">Continuer</button>`;ov.hidden=false};
window.MQresNeg=()=>{MQres('A',[['relance',1],['bouclier',1]]);const k=document.querySelector('.bresA .bk');k.classList.add('neg');k.insertAdjacentHTML('beforeend','<i>−1</i>')};
})();
