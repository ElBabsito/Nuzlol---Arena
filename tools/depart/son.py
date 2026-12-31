# départ d'un champion (31/12) : vent, carte qui se retourne (1,5 s), lettre qui tombe, lanterne qui grince en s'éloignant (2,5 à 7,5 s), le vent l'emporte. python3 son.py DOSSIER_SOURCES SORTIE ; mêmes sources que tools/herse/son.py + lecture des pages (snd/jtab)
import os,sys
a=sys.argv;sys.argv=a[:3]+['rien'];exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../herse/son.py')).read().replace("os.path.dirname(os.path.abspath(__file__))",repr(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../herse'))))
L=7.4;s=Son(L);t=s.t;DOS,VA,BORD,FIN=1.3,2.15,3.75,5.35
env=np.interp(t,[0,.6,2.1,3.4,4.9,6,L],[.0,.32,.3,.42,1,.45,0])*(1+.18*np.sin(6.283*.31*t)+.1*np.sin(6.283*.83*t))
for w,pn in((0,-.45),(1,.45)):v=np.resize(vent[w*30000:],s.N);s.add(0,(bp(v,140,700)*.9+bp(v,500,1700)*np.interp(t,[0,3.2,4.9,L],[.12,.2,.75,.1]))*env,.62,pn)
x=load('flip3');s.add(DOS+.1,vit(x,.72),.5);s.add(DOS+.34,vit(x,.6),.22,.2)
j=load('jtab')
for k,(dt,g) in enumerate(((.55,.16),(.85,.12),(1.2,.1),(1.62,.2))):s.add(DOS+dt,hp(vit(j,1.15+.1*k),500),g,.3)
gr=brut('100-cc0-metal-and-wood-sfx/x/wood_squeak_01.ogg');fe=brut('100-cc0-metal-and-wood-sfx/x/keys_03.ogg');n=0;q=.35
while q<5.1:
    d=np.interp(q,[0,VA,BORD,FIN],[1,1,.6,.07]);co=np.interp(q,[0,VA,BORD,FIN],[3600,3600,2200,600]);g=d*(1 if q>VA else .45)
    s.add(q,fondu(lp(hp(vit(gr,(.92 if n%2 else 1.06)*.8),500),co),.02,.08),.13*g,.18);s.add(q+.07,lp(vit(fe,.62+.05*(n%3)),co),.075*g,.2);n+=1;q+=.78 if q>VA else 1.1
s.fin('depart',0,1.15,.6,1.2)
# la lettre qu'on ouvre (dépliage, classes .dpf) : frôlement, sceau qui cède (0,6), pli vers la droite (0,8 à 1,35), pli vers le bas (1,4 à 2)
s=Son(2.8);o=load('jopen');s.add(.05,hp(vit(j,.95),400),.3)
n=int(.05*sr);u=np.arange(n)/sr
for at,g in((.6,.6),(.622,.35),(.66,.18)):s.add(at,bp(s.r.normal(size=n),900,4200)*np.exp(-u*150),g)
s.add(.6,vit(brut('100-cc0-metal-and-wood-sfx/x/wood_hit_09.ogg'),1.5)[:int(.12*sr)],.22)
for at,v,g,pn in((.8,.8,.6,.35),(1.06,1.05,.42,.45),(1.4,.72,.65,0),(1.72,.95,.5,-.1)):s.add(at,hp(vit(j,v),220),g,pn)
s.add(.82,hp(vit(o,.9),300)[:int(.7*sr)],.25,.2);s.add(1.44,hp(vit(o,.78),260)[:int(.8*sr)],.28)
s.fin('lettre',0,2.1,.6,.4)
