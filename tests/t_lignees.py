# Lignées d'évolution (lignees.json) : complètes, dans l'ordre des prix, images présentes et différentes, choix de l'utilisateur intacts et prioritaires
import json, os, sys, copy
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lignees as T
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
P, C = T.lis(); G = json.load(open(os.path.join(ROOT, 'lignees.json'), encoding='utf-8')); SK = json.load(open(os.path.join(ROOT, 'skins.json')))
chk(G == T.construit(P, C)[0], 'lignees.json à jour (lancer tools/lignees.py)'); chk(set(G) == set(SK), 'les 173 champions')
def vign(c, n): return np.asarray(Image.open(os.path.join(ROOT, f'skins/p/{c}_{n}.webp')).convert('RGB').resize((64, 36)), float)
for x in P['d']:
    c = x['c']; prix = {k[0]: k[2] for k in x['k']}; dispo = {n for n, _ in SK[c]}; o = G[c]
    chk(1 <= len(o['l']) <= 4, f'{c} : 1 à 4 lignées'); chk(len({l['n'] for l in o['l']}) == len(o['l']), f'{c} : noms différents')
    if c in C: chk(o['own'] == 1 and [l['s'] for l in o['l']] == [l['s'] for l in C[c]['l'] if 0 not in l['s']], f'{c} : choix de l’utilisateur intacts')
    for l in o['l']:
        V = [i for i in l['s'] if i > 0]; q = f"{c} {l['n']} {l['s']}"
        chk(len(l['s']) == 3 and V and len(set(V)) == len(V) and set(V) <= dispo, q + ' : skins valides'); chk([e is None for e in l['e']] == [i < 0 for i in l['s']] and all(e in T.NOMS for e in l['e'] if e), q + ' : éléments')
        if not o['own']:
            chk([prix[i] for i in V] == sorted(prix[i] for i in V), q + ' : du moins cher au plus cher'); chk(l['s'][:len(V)] == V, q + ' : évolutions à 3, puis 5, puis 7')
            chk(len(V) >= min(2, len(dispo) - 1), q + ' : au moins 2 skins')
            W = [vign(c, i) for i in V]; chk(all(abs(a - b).mean() > 6 for a, b in zip(W, W[1:])), q + ' : images vraiment différentes')
    if not o['own']: U = [i for l in o['l'] for i in l['s'] if i > 0]; chk(len(U) == len(set(U)), f'{c} : aucun skin dans deux lignées')
# ajout au fil de l'eau : priorité, -1, case vide, nom et éléments choisis à la main
N = copy.deepcopy(C); N['Warwick'] = {'l': [{'e': 'glace', 's': [45, 46, -1], 'n': 'Le loup blanc', 'es': [None, 'feu', None]}, {'e': 'feu', 's': [6, 0, 0]}], 'ok': False}; N['Zed'] = {'l': [{'e': 'feu', 's': [0, 0, 0]}]}; N['Jinx'] = {'l': []}
O, A = T.construit(P, N)
chk(O['Warwick'] == {'own': 1, 'l': [{'s': [45, 46, -1], 'e': ['glace', 'feu', None], 'n': 'Le loup blanc'}]}, 'ajout : nom, éléments, lignée pas finie mise de côté')
chk(O['Zed'] == G['Zed'] and O['Jinx'] == G['Jinx'], 'ajout : rien de fini, proposition gardée'); chk(all(O[c] == G[c] for c in G if c not in N or c in C), 'ajout : les autres champions ne bougent pas'); chk(len(A) == 4, f'avertissements {A}')
N = copy.deepcopy(C); N['Blitzcrank'] = {'l': [{'e': 'ombre', 's': [1, 20, -1], 'b': {'j': 1, 's': 21, 'e': 'lumiere'}}, {'e': 'acier', 's': [4, 11, -1], 'b': {'j': 1, 's': 0, 'e': None}}]}; O, A = T.construit(P, N); chk(O['Blitzcrank']['l'][0]['b'] == [1, 21, 'lumiere'] and 'b' not in O['Blitzcrank']['l'][1], '2e choix transmis au jeu, case vide ignorée')
print(f'{ok} OK, {fail} échec(s)'); sys.exit(bool(fail))
