B='/home/claude/at/';A='/home/claude/mock/at/'
s=open(B+'atelier.js',encoding='utf-8').read();t=open(B+'index.html',encoding='utf-8').read()
def r(a,b):
    global s;assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
r("// ---------- l'écran : l'arbre ----------","""// ---------- départ commun : les lignées qui ont le même premier skin (à 3 victoires) partagent une seule carte ----------
const commun = (L, a) => { const s = L[a]?.s[0]; return s > 0 && !bif(L[a], 0) ? L.map((l, i) => l.s[0] === s && !bif(l, 0) ? i : -1).filter(i => i >= 0) : [a] };
// élément du départ commun : celui des lignées si elles sont d'accord, sinon celui du skin
const elCom = (L, g) => g.every(i => L[i].e === L[g[0]].e) ? L[g[0]].e : sk(L[g[0]].s[0])[3];
// paquets de colonnes voisines : [[0],[1,2]]
const paquets = L => { const P = []; L.forEach((l, a) => { const g = commun(L, a), d = P.at(-1); if (d && g.length > 1 && g.includes(d[0])) d.push(a); else P.push([a]) }); return P };
// ---------- l'écran : l'arbre ----------""")
r("""${[2, 1, 0].map(j => cas(l, a, j) + `<div class="tige" ${coul(el(l, j))}></div>`).join('')}</div>`).join('')}</div>""",
"""${[2, 1].map(j => cas(l, a, j) + `<div class="tige" ${coul(el(l, j))}></div>`).join('')}</div>`).join('')}${paquets(L).map(P => { const m = P.length, l = L[P[0]]; return m < 2 ? `<div class="bas seule" style="grid-column:${P[0] + 1}">${paquets(L).some(p => p.length > 1) ? `<div class="tige" ${coul(el(l, 1))}></div>` : ''}${cas(l, P[0], 0)}<div class="tige" ${coul(el(l, 0))}></div></div>` : `<div class="bas com" style="grid-column:${P[0] + 1}/span ${m}"><svg class="four" viewBox="0 0 100 40" preserveAspectRatio="none" aria-hidden="true">${P.map((a, i) => { const x = (i + .5) / m * 100; return `<path ${coul(L[a].e)} d="M50 40C50 14 ${x} 28 ${x} 0"/>` }).join('')}</svg><div class="une" style="width:${100 / m}%">${uneCase({...l, e: elCom(L, P)}, P.includes(ui.a) ? ui.a : P[0], 0, 0).replace('<span class="n">', '<span class="n"><small>Départ commun</small>')}<div class="tige" ${coul(elCom(L, P))}></div></div></div>` }).join('')}</div>""")
r("""${L.map((l, a) => { const x = (a + .5) / n * 100; return `<path ${coul(l.e)} d="M${x} 0C${x} 34 50 20 50 56"/>` }).join('')}""","""${paquets(L).map(P => { const x = (P[0] + P.length / 2) / n * 100; return `<path ${coul(P.length > 1 ? elCom(L, P) : L[P[0]].e)} d="M${x} 0C${x} 34 50 20 50 56"/>` }).join('')}""")
r("""const titre = L => L[ui.a] ?""","""const titre = L => ui.j === 0 && commun(L, ui.a).length > 1 ? 'Départ commun, 3 victoires' : L[ui.a] ?""")
r("""return (act > 0 ? `<div class="lb">Élément""","""const G = j === 0 && l ? commun(etat().l, ui.a) : []; if (G.length > 1) ea2 = elCom(etat().l, G);
  return (G.length > 1 ? `<div class="deux dc"><p>Partagé par « ${G.map(i => h(nomDe(etat().l, i))).join(' » et « ')} ». Le changer ici le change pour les deux.</p><button class="bt" data-sep>Séparer</button></div>` : '') + (act > 0 ? `<div class="lb">Élément""")
s=s.replace('aria-pressed="${e === ea}"','aria-pressed="${e === (ea2 ?? ea)}"');r("l && act > 0 && !l.b && X()","l && act > 0 && !l.b && G.length < 2 && X()");r("function choix() {","function choix() { let ea2;")
r("t = l ? nomDe(L, a) : 'Première lignée'","t = j0() && commun(L, a).length > 1 ? 'Départ commun' : l ? nomDe(L, a) : 'Première lignée'");r("let quoi = null,","const j0 = () => ui.j === 0; let quoi = null,")
s=s.replace('class="une" style="width:${100 / m}%"','class="une" style="width:calc((100% + var(--g)) / ${m} - var(--g))"')
open(A+'atelier.js','w',encoding='utf-8').write(s)
t=t.replace("</style>\n<header","""/* départ commun */
.B{--g:10px}.co{row-gap:0}.rac{width:calc(100% + var(--g))!important;margin:0 calc(var(--g)/-2)}.bas{display:grid}.four{display:block;width:calc(100% + var(--g));height:44px;margin:0 calc(var(--g)/-2);overflow:visible}.four path{fill:none;stroke:var(--e);stroke-width:4;vector-effect:non-scaling-stroke}.seule{display:flex;flex-direction:column;align-self:stretch}.seule>.tige:first-child{flex:1;margin:0 auto}.une{margin:auto}.une .n small{display:block;color:var(--gold2);font:700 13px/1.3 Cinzel,serif}.dc{border:1px solid var(--line);border-radius:9px;padding:10px 12px;background:var(--card)}.dc p{color:var(--ink)}
.co>div:not(.bas){padding-bottom:0}
@media(max-width:899px){.B{--g:6px}.une{width:62%!important}}
</style>
<header""");assert 'départ commun */' in t
t=t.replace('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;600&display=swap','polices.css')
open(A+'index.html','w',encoding='utf-8').write(t)
