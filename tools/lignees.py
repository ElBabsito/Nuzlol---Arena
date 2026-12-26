#!/usr/bin/env python3
"""Fabrique lignees.json (les lignées d'évolution lues par le jeu).
   tools/lignees/propositions.json  propositions de départ (même fichier que celui de la page « Lignées des champions »)
   tools/lignees/choix.jsonl        choix de l'utilisateur : copie de la base de la page (db_list, collection « lignees »), un champion par ligne
   LES CHOIX DE L'UTILISATEUR PASSENT TOUJOURS AVANT LES PROPOSITIONS, champion par champion, même pas encore validés.
Pour ajouter ses nouvelles lignées : relire la base, remplacer choix.jsonl, lancer `python3 tools/lignees.py`, puis tests/t_lignees.py.
Sortie : {"Ahri": {"own": 1, "l": [{"s": [skin à 3, 5, 7 victoires ; -1 = pas d'évolution], "e": [élément de chacune], "n": nom}]}}
Champ facultatif "b": [palier 0 à 2, skin, élément] = 2e choix : à ce palier, le joueur choisit entre s[palier] et ce skin.
Champ "c" (sortie) : départ commun, élément de la 1re évolution partagée = "ec" s'il est choisi dans l'atelier, sinon celui des lignées, sinon celui du skin s'il est dans l'une d'elles, sinon celui de la 1re.
Champ facultatif "na" : nom gardé tout seul quand la lignée a été déplacée dans l'atelier ; il ne vaut que tant que l'élément "e" reste celui-là.
Une lignée où il reste une case vide (0) n'est pas encore prête : elle est laissée de côté et signalée."""
import json, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lignees'); ROOT = os.path.dirname(os.path.dirname(D))
# noms automatiques : 1er seul, sinon 2e, 3e, 4e (comme nomDe() de l'atelier)
NOMS = {'feu': ['du feu', 'des flammes', 'des braises', 'du brasier'], 'glace': ['de la glace', 'du givre', 'des neiges', 'du blizzard'],
 'nature': ['de la nature', 'des forêts', 'des fleurs', 'des esprits'], 'ombre': ['de l’ombre', 'des ténèbres', 'du sang', 'des spectres'],
 'machine': ['des machines', 'des circuits', 'des néons', 'des rouages'], 'etoiles': ['des étoiles', 'des astres', 'du cosmos', 'des comètes'],
 'eau': ['des marées', 'des vagues', 'des abysses', 'des récifs'], 'lumiere': ['de la lumière', 'de l’aube', 'du soleil', 'de l’or'],
 'acier': ['de l’acier', 'des lames', 'des boucliers', 'des conquérants'], 'victoire': ['des champions', 'des trophées', 'de l’arène', 'des légendes'],
 'farce': ['des farceurs', 'des fêtards', 'des gourmands', 'des clowns']}
def construit(props, choix):
    out, avert = {}, []
    for x in props['d']:
        c, K = x['c'], {k[0]: k for k in x['k']}
        base = [{'s': s, 'e': next(K[i][3] for i in s if i > 0)} for s in x['l']]
        L, own = base, 0
        if c in choix:
            tous = choix[c].get('l') or []; pret = [l for l in tous if 0 not in l['s'] and any(i > 0 for i in l['s'])]
            if len(pret) < len(tous): avert.append(f'{c} : {len(tous) - len(pret)} lignée(s) pas finie(s), laissée(s) de côté')
            if pret: L, own = pret, 1
            else: avert.append(f'{c} : aucune lignée finie, proposition gardée')
        R = []
        for a, l in enumerate(L):
            p = next(j for j, i in enumerate(l['s']) if i > 0); es = l.get('es') or [None] * 3
            e = [None if i < 0 else l['e'] if j == p else es[j] or K[i][3] for j, i in enumerate(l['s'])]
            m = sum(b['e'] == l['e'] for b in L); r = sum(b['e'] == l['e'] for b in L[:a])
            B = l.get('b'); two = {'b': [B['j'], B['s'], B.get('e') or K[B['s']][3]]} if B and B.get('s') and l['s'][B['j']] > 0 else {}
            R.append({'s': l['s'], 'e': e, **two, 'n': l.get('n') if l.get('n') and l.get('na', l['e']) == l['e'] else 'Lignée ' + NOMS[l['e']][min(3, r + 1) if m > 1 else 0]})
        # départ commun : plusieurs lignées au même skin à 3 victoires (sans 2e choix à ce palier) ; c = élément de cette évolution
        for l in L:
            g = [i for i, z in enumerate(L) if z['s'][0] > 0 and z['s'][0] == l['s'][0] and (z.get('b') or {}).get('j') != 0]
            if len(g) < 2: continue
            E = [L[i]['e'] for i in g]; ec = next((L[i]['ec'] for i in g if L[i].get('ec')), None)
            for i in g: R[i]['c'] = ec or (E[0] if len(set(E)) == 1 else K[l['s'][0]][3] if K[l['s'][0]][3] in E else E[0])
        out[c] = {'own': own, 'l': R}
    return out, avert
def lis():
    ch = {o['id']: o['data'] for o in map(json.loads, filter(str.strip, open(os.path.join(D, 'choix.jsonl'), encoding='utf-8')))}
    return json.load(open(os.path.join(D, 'propositions.json'), encoding='utf-8')), ch
if __name__ == '__main__':
    P, C = lis(); inconnus = set(C) - {x['c'] for x in P['d']}
    if inconnus: sys.exit(f'champions inconnus : {inconnus}')
    O, A = construit(P, C)
    json.dump(O, open(os.path.join(ROOT, 'lignees.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f"{len(O)} champions, {sum(len(o['l']) for o in O.values())} lignées, choix de l'utilisateur : {[c for c in O if O[c]['own']]}"); [print('  ', a) for a in A]
