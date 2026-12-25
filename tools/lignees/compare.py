#!/usr/bin/env python3
"""Compare l'atelier (export db_list de la collection « lignees », un document par ligne) avec le jeu (choix.jsonl), puis met à jour choix.jsonl et lignees.json.
usage : python3 tools/lignees/compare.py export.txt [--ecrire]      sans --ecrire : montre seulement les différences"""
import json,os,subprocess,sys
D=os.path.dirname(os.path.abspath(__file__));lis=lambda f:{o['id']:o for o in map(json.loads,filter(str.strip,open(f,encoding='utf-8')))}
N=lis(sys.argv[1]);A=lis(os.path.join(D,'choix.jsonl'));K={x['c']:{k[0]:k[1] for k in x['k']} for x in json.load(open(os.path.join(D,'propositions.json'),encoding='utf-8'))['d']}
nom=lambda c,s:'(vide)' if s==0 else 'rien' if s<0 else K[c].get(s,s)
def dit(c,l):b=l.get('b');return (l.get('n') or l['e'])+' : '+' > '.join(str(nom(c,s))+(f" OU {nom(c,b['s'])}" if b and b['j']==j else '') for j,s in enumerate(l['s']))
n=0
for c in sorted(N):
    a,b=A.get(c,{}).get('data',{}),N[c]['data']
    if a.get('l')==b.get('l') and a.get('ok')==b.get('ok'):continue
    n+=1;print(f"{c} : {'NOUVEAU' if not a else 'MODIFIÉ' if a.get('l')!=b.get('l') else 'validation seulement'}{'' if b.get('ok') else ' (pas validé)'}");[print('   ',dit(c,l)) for l in b['l'] if l not in (a.get('l') or [])]
print(f"{n} différence(s) ; validés : {sum(bool(o['data'].get('ok')) for o in N.values())} sur {len(K)} ; absents de l'export : {sorted(set(A)-set(N)) or 'aucun'}")
if '--ecrire' in sys.argv:
    for o in N.values():o.pop('notice',None)
    open(os.path.join(D,'choix.jsonl'),'w',encoding='utf-8').write(''.join(json.dumps(N[c],ensure_ascii=False,separators=(',',':'))+'\n' for c in N));subprocess.run([sys.executable,os.path.join(D,'../lignees.py')],check=True)
