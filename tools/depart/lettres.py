# lettres.txt (une ligne par champion : Nom|phrase|phrase) -> lettres.json, avec les apostrophes et les espaces françaises
import json,os,re
R=os.path.dirname(os.path.abspath(__file__));L={}
for l in open(R+'/lettres.txt',encoding='utf8').read().strip().split('\n'):
    k,*p=l.split('|');assert k not in L,k;v='\n'.join(p)
    for a,b in (("'",'’'),(' ?','\u202f?'),(' !','\u202f!'),(' ;','\u202f;'),(' :','\u00a0:'),('« ','«\u00a0'),(' »','\u00a0»')):v=v.replace(a,b)
    v=re.sub(r'(?<=\w)-(?=\w)','-\u2060',v)# jamais de coupure à un trait d'union
    L[k]=v
S=json.load(open(R+'/../../skins.json'));assert set(S)==set(L),set(S)^set(L)
json.dump(dict(sorted(L.items())),open(R+'/../../lettres.json','w',encoding='utf8'),ensure_ascii=False,indent=0);print(len(L),'lettres')
