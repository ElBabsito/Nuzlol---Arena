# Rencontres sur PC (24/12) : l'action principale est toujours à gauche, « Refuser » à droite, moitié-moitié (pacte, défi, voyageur)
from playwright.sync_api import sync_playwright
import srv
srv.serve(); F = 0; T = ['Garen', 'Ahri', 'Jinx']
def mk(g, ev): return {'f2': 1, 'ev2': 1, 'n': 1, 'start': 'x', 'team': T, 'dead': [], 'active': 'Garen', 'wins': g - 1, 'losses': 0, 'caps': (g - 1) // 3, 'camps': [10, 20, 30, 40], 'camp': 9, 'log': [{'c': T[i % 3], 'r': 'V', 't': 'x', 'h': i, 'sk': 0} for i in range(g - 1, 0, -1)], 'build': {c: 'AP' for c in T}, 'rerolls': 0, 'top1': 0, 'ev': {'g': g, 'st': 0, **ev}}
E = {'pacte': (8, {'k': 'pact', 'o': [{'k': 'bouclier', 'p': 'epuis', 'c': 'Ahri'}, {'k': 'relance', 'p': 'fatigue'}, {'k': 'grace', 'p': 'maigre'}]}, 'pOk', 'pNo'), 'défi': (11, {'k': 'defi', 'o': [{'id': 'zero', 'cs': T}, {'id': 'build'}]}, 'dOk', 'dNo'), 'voyageur': (7, {'k': 'surp', 's': 'voyageur'}, 'vGo', 'vNo')}
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in ((1280, 720), (1920, 1080), (2560, 1440)):
        c = b.new_context(viewport={'width': W, 'height': H}, service_workers='block'); srv.routes(c, ev=True); g = c.new_page(); g.goto('http://127.0.0.1:8765/index.html')
        for n, (h, ev, a, z) in E.items():
            g.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(h, ev)); g.reload(); g.wait_for_timeout(400); g.click('.evstep'); g.wait_for_selector('#' + a); g.wait_for_timeout(500); x, y = g.locator('#' + a).bounding_box(), g.locator('#' + z).bounding_box()
            if not (x['x'] + x['width'] <= y['x'] and abs(x['width'] - y['width']) < 2 and x['y'] == y['y']): F += 1; print('ÉCHEC', W, n, x, y)
            if W == 1920: g.wait_for_timeout(1500); g.screenshot(path=f'{srv.SHOTS}/boutons_{a}.png')
        c.close()
    b.close()
print('boutons OK' if not F else F); raise SystemExit(F > 0)
