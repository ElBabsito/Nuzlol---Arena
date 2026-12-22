#!/usr/bin/env python3
"""Met les images des skins dans le jeu (dossier skins/), en version allégée WebP.
   skins/t/<Champion>_<n>.webp  vignette ronde (160x160)       skins > 0
   skins/l/<Champion>_<n>.webp  image de la grille des skins (308x560), tous les skins
   skins/p/<Champion>_<n>.webp  grande illustration (1280x720) : Équipe, fiche, évolutions ; tous les skins
   skins/g/<Champion>_0.webp    grande carte sur PC (760x720, centre de l'illustration), Classique seulement
   skins/liste.json             fichiers présents (le jeu les télécharge en arrière-plan)
Quand Riot sort de nouveaux skins : mettre skins.json à jour, puis lancer `python3 tools/skins_pack.py`
(seules les images manquantes sont téléchargées). Il faut Pillow : pip install pillow."""
import json, os, io, ssl, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DD = 'https://ddragon.leagueoflegends.com/cdn/img/champion/'
ddk = lambda c: 'FiddleSticks' if c == 'Fiddlesticks' else c
SETS = {'t': ('tiles', (160, 160), 72, False), 'l': ('loading', (308, 560), 65, True), 'p': ('centered', (1280, 720), 68, True), 'g': ('centered', (1280, 720), 82, True)}
ca = os.path.expanduser('~/.ccr/ca-bundle.crt')
CTX = ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()
def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'nuzlocke-arena'}), context=CTX, timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return None
        except Exception: pass
        time.sleep(1 + k * 2)
    return False
def job(a):
    s, c, n = a; folder, size, q, _ = SETS[s]
    out = os.path.join(ROOT, 'skins', s, f'{c}_{n}.webp')
    if os.path.exists(out): return (s, c, n, 'ok')
    src = os.path.join(os.environ.get('NZRAW', '-'), f'{c}_{n}.jpg')  # NZRAW : dossier d'illustrations « centered » déjà téléchargées
    b = open(src, 'rb').read() if folder == 'centered' and os.path.exists(src) else get(f'{DD}{folder}/{ddk(c)}_{n}.jpg')
    if not b: return (s, c, n, 'absent' if b is None else 'erreur')
    im = Image.open(io.BytesIO(b)).convert('RGB')
    if im.size != size: im = im.resize(size, Image.LANCZOS)
    if s == 'g': im = im.crop((260, 0, 1020, 720))
    im.save(out, 'webp', quality=q, method=6)
    return (s, c, n, 'ok')
def main():
    sk = json.load(open(os.path.join(ROOT, 'skins.json')))
    for s in SETS: os.makedirs(os.path.join(ROOT, 'skins', s), exist_ok=True)
    jobs = [(s, c, n) for c, l in sk.items() for n, _ in l for s, v in SETS.items() if (n == 0 if s == 'g' else n or v[3])]
    res = []; t0 = time.time()
    with ThreadPoolExecutor(8) as ex:
        for i, r in enumerate(ex.map(job, jobs)):
            res.append(r)
            if i % 250 == 0: print(f'{i}/{len(jobs)} {time.time()-t0:.0f}s', flush=True)
    bad = [r for r in res if r[3] != 'ok']
    files = sorted(f'skins/{s}/{c}_{n}.webp' for s, c, n, st in res if st == 'ok')
    tot = sum(os.path.getsize(os.path.join(ROOT, f)) for f in files)
    json.dump({'n': len(files), 'octets': tot, 'f': files}, open(os.path.join(ROOT, 'skins', 'liste.json'), 'w'), separators=(',', ':'))
    print(f'{len(files)} images, {tot/1e6:.1f} Mo ; absentes chez Riot : {len([b for b in bad if b[3]=="absent"])} ; erreurs : {len([b for b in bad if b[3]=="erreur"])}')
    for b in bad[:40]: print('  ', b)
    return 1 if any(b[3] == 'erreur' for b in bad) else 0
if __name__ == '__main__': sys.exit(main())
