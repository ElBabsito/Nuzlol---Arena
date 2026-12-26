# Variante « plantée » (plus petite, sans rochers, teinte de nuit, pied dans la neige). Drapeau du sommet : détoure l'image Gemini (fond vert) et fabrique une planche de N images où le tissu ondule. python3 drapeau2.py -> /home/claude/w/dr ou dossier donné
import sys, os, math, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); O = sys.argv[1]
a = np.asarray(Image.open(D + '/src-drapeau-gemini.jpg').convert('RGB')).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
ex = g - np.maximum(r, b); al = 1 - np.clip((ex - 25) / 175, 0, 1); al[(ex > 60) & (np.hypot(*(np.mgrid[0:1024, 0:1024] - np.array([555, 437])[:, None, None])) < 130)] = 0  # halo vert de la lanterne retiré (le jeu dessine le sien)
c = (a - (1 - al[..., None]) * np.array([0, 255, 0], np.float32)) / np.maximum(al[..., None], .05); m = np.maximum(c[..., 0], c[..., 2]); c[..., 1] = np.minimum(c[..., 1], m * 1.0 + 2)
yy, xx = np.mgrid[0:1024, 0:1024]; pole = np.abs(xx - (388 + (yy - 640) * .085)) < 23
al[(yy > 795) & ~pole] = 0; al[yy > 872] = 0  # rochers retirés, seul le mât reste
lum = c.mean(2, keepdims=True); hot = np.clip(1 - np.hypot(xx - 437, yy - 553) / 75, 0, 1)[..., None]  # lanterne gardée chaude
nuit = (c * .86 + lum * .14) * np.array([.84, .82, .84], np.float32); c = nuit * (1 - hot) + c * hot
def tas(X, w, h):  # petit tas de neige : clair côté lune (gauche), ombre à droite, comme la pointe
    t = (xx - X) / w; top = 884 - h * np.clip(1 - np.abs(t) ** 1.7, 0, 1) - 5 * np.sin(xx / 13.) * (1 - np.abs(t)).clip(0, 1); return np.clip((yy - top) / 5, 0, 1) * (np.abs(t) < 1), t
m_, t_ = tas(404, 100, 50); k_ = np.clip((t_ + .05) * 3.2 + (yy - 850) / 60, 0, 1)[..., None]
nei = np.array([196, 210, 225], np.float32) * (1 - k_) + np.array([104, 121, 143], np.float32) * k_; m_ = m_[..., None] * np.clip((915 - yy) / 32, 0, 1)[..., None]
c = nei * m_ + c * (1 - m_); al = np.maximum(al, m_[..., 0]) if True else al
c = np.clip(c, 0, 255); P = np.dstack([c * al[..., None], al * 255])  # prémultiplié
N, H = 40, 200; X0, Y0, X1, Y1 = 236, 58, 876, 916; X = 470; L = 390; pad = 24
W = round((X1 - X0) * H / (Y1 - Y0)); R = []
xs = np.arange(1024)
for n in range(N):
    p = 2 * math.pi * n / N; F = P.copy(); u = np.clip((xs - X) / L, 0, 1.05); dy = u ** 1.35 * (17 * np.sin(5.2 * u - p) + 6 * np.sin(9.5 * u - 2 * p + 1)); sl = np.gradient(dy); sh = 1 + np.clip(-sl * 1.1, -.2, .2) * np.minimum(1, u * 3)
    for x in range(X, 1024):
        col = P[150:600, x]; y = np.arange(150, 600) - dy[x]; y0 = np.floor(y).astype(int); f = (y - y0)[:, None]; T = P[:, x]
        v = T[np.clip(y0, 0, 1023)] * (1 - f) + T[np.clip(y0 + 1, 0, 1023)] * f; v[:, :3] *= sh[x]; v[:, :3] = np.minimum(v[:, :3], v[:, 3:4]); F[150:600, x] = v
    q = Image.fromarray(np.clip(F[Y0:Y1, X0:X1], 0, 255).astype('uint8'), 'RGBa').resize((W, H), Image.LANCZOS).convert('RGBA'); R.append(q)
S = Image.new('RGBA', (W * N, H))
for i, q in enumerate(R): S.paste(q, (i * W, 0))
S.save(O + '/drapeau.webp', quality=88, method=6); R[0].save(O + '/drapeau-1.png'); print(W, H, N, S.size, os.path.getsize(O + '/drapeau.webp'))
Z = Image.new('RGB', (W * 5, H * 2), (20, 34, 56))
for i in range(10): Z.paste(R[i * 4], (i % 5 * W, i // 5 * H), R[i * 4])
Z.save(O + '/planche.png')
