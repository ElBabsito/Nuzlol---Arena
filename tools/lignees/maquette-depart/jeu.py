# maquette « départ commun » dans le jeu : L[i].d = lignées réunies par le même premier skin ; o.li = cartes nommées par lignée (choix de la branche)
import re
R='/home/claude/nuzlol---arena/';s=open(R+'index.html',encoding='utf-8').read()
def r(a,b):
    global s;assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("""<path stroke="url(#evfo)" stroke-width="3" stroke-dasharray="1 13" d="M${x} 116V8"/>""","""${L[i].d?`<g class="fk">${L[i].d.map((z,k)=>{const X2=x+(k-(L[i].d.length-1)/2)*250,D=`M${x} 122C${x} 60 ${X2} 92 ${X2} 4`;return `<g style="--c:${col({e:[z.e]})}"><path class="o" d="${D}"/><path class="p" stroke="url(#evfo)" d="${D}"/><path class="f" d="${D}"/><path class="k" pathLength="100" d="${D}"/></g>`}).join('')}</g>`:o&&o.li?'':`<path stroke="url(#evfo)" stroke-width="3" stroke-dasharray="1 13" d="M${x} 116V8"/>`}""")
r("""const m=o?[0,'',l.n]:""","""const m=o&&!o.li?[0,'',l.n]:""")
r("""<b><i>${esc(m[1])}</i> <u>${esc(m[2])}</u></b>""","""${l.d?`<b class="dd"><i>Lignée</i>${l.d.map((z,k)=>(k?'<i class="ou">ou</i>':'')+`<u>${esc(z.n.replace(/^Lignée\\s+/,''))}</u>`).join('')}</b>`:`<b><i>${esc(m[1])}</i> <u>${esc(m[2])}</u></b>`}""")
r(""".ear .li{position:absolute;""",""".br .fk .p{stroke:url(#evfk);stroke-width:3.4}.br .fk{transition:transform .34s}.br .on .fk{transform:translateY(calc(-50px))}.li b.dd{bottom:calc(40 * var(--e));line-height:1.08}.li b.dd u{font-size:86%}.li b.dd .ou{font-size:calc(22 * var(--e));line-height:1.1;color:var(--gold)}
.ear .li{position:absolute;""")
r("""<stop offset="1" stop-color="#E6CB86"/></linearGradient></defs>""","""<stop offset="1" stop-color="#E6CB86"/></linearGradient><linearGradient id="evfk" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="120"><stop offset="0" stop-color="#E6CB86" stop-opacity=".3"/><stop offset=".55" stop-color="#E6CB86"/></linearGradient></defs>""")
open('index.html','w',encoding='utf-8').write(s)
