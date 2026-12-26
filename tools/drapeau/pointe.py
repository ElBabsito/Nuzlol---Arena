# Drapeau peint dans la pointe par Gemini (src-pointe-gemini.jpg = morceau 850,20-1450,620 de montagne-v1, en 1024) :
# détache le drapeau par différence avec la montagne d'origine et le fait onduler (40 images). python3 pointe.py sortie
# Dans le jeu depuis nz-v36 : img/drapeau-v1.webp, à 0,68 fois la taille peinte (.pkd dans index.html).
import sys, os, math, numpy as np, cv2
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); O = sys.argv[1]
m = Image.open(D + '/../../img/montagne-v1.webp').convert('RGB').crop((850, 20, 1450, 620)).resize((1024, 1024), Image.LANCZOS)
B = np.asarray(m).astype(np.float32); G = np.asarray(Image.open(D + '/src-pointe-gemini.jpg').convert('RGB')).astype(np.float32)
X0, Y0, X1, Y1 = 456, 290, 616, 506
print('écart montagne', np.abs(B[600:] - G[600:]).mean(), 'ciel', np.abs(B[290:450, 620:760] - G[290:450, 620:760]).mean())
g, b = G[Y0:Y1, X0:X1], cv2.GaussianBlur(B, (0, 0), 3)[Y0:Y1, X0:X1]; yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
sky = np.median(G[300:450, 620:700].reshape(-1, 3), 0); d = np.abs(g - sky).max(2); al = np.clip((d - 14) / 30, 0, 1)
hal = np.hypot(xx - 501, yy - 413); lan = (np.abs(xx - 501) < 9) & (np.abs(yy - 412) < 14); pole = np.abs(xx - (481 + (yy - 330) * .072)) < 6.5
pm = np.clip(6.2 - np.abs(xx - (482.3 + (yy - 330) * .072)), 0, 1); le = np.clip((1.12 - np.hypot((xx - 501) / 6.8, (yy - 412.5) / 10.5)) * 6, 0, 1); an = np.clip(2 - np.abs(xx - 498), 0, 1) * (yy < 405)
bas = np.clip((yy - 404) / 2, 0, 1) * (xx < 540); al = al * (1 - bas) + np.maximum(pm * (yy < 485), le) * bas  # sous le tissu : seulement le mât et la lanterne
al[(yy > 408) & (xx > 512)] = np.where(yy < 409, al, 0)[(yy > 408) & (xx > 512)]; al[(yy < 404) & (xx < 472)] = 0  # halo retiré (le jeu dessine le sien), ciel nettoyé
al = cv2.GaussianBlur(al, (0, 0), .5)
c = np.clip((g - (1 - al[..., None]) * sky) / np.maximum(al[..., None], .25), 0, 255)
# pied : la neige repeinte par Gemini, fondue sur les bords
ft = np.clip(1.25 - np.hypot((xx - 494) / 20, (yy - 484) / 15), 0, .3) / .3; dn = G.mean(2)[Y0:Y1, X0:X1]; ft *= np.clip((dn - 120) / 40, 0, 1) * (yy > 464)
al = np.where(yy > 470, np.maximum(ft, al * (yy < 484)), al); c = np.where((yy > 470)[..., None], g, c)
P = np.dstack([c * al[..., None], al * 255]).astype(np.float32); K = 2; P = cv2.resize(P, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC); P = np.clip(P, 0, 255); P[..., :3] = np.minimum(P[..., :3], P[..., 3:])
h, w = P.shape[:2]; X, L = (491 - X0) * K, 104 * K; N, H = 40, 216; W = 160; R = []
gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); u = np.clip((gx - X) / L, 0, 1.05)
fl = np.clip((404 - Y0 + 3 - gy / K) / 4, 0, 1)  # seulement le tissu, pas la lanterne ni le mât
for n in range(N):
    p = 2 * math.pi * n / N; k = 8.4 / 17
    dy = u ** 1.35 * (17 * np.sin(5.2 * u - p) + 6 * np.sin(9.5 * u - 2 * p + 1)) * k; F = cv2.remap(P, gx, gy - dy, cv2.INTER_LINEAR)
    sh = 1 + np.clip(-np.gradient(dy, axis=1) * 1.1, -.2, .2) * np.minimum(1, u * 3); F[..., :3] = np.minimum(F[..., :3] * sh[..., None], F[..., 3:])
    F = np.where((gy / K < 420 - Y0)[..., None] & (gx > X + 24)[..., None] | (gy / K < 402 - Y0)[..., None], F, P)
    R.append(Image.fromarray(np.clip(F, 0, 255).astype('uint8'), 'RGBa').resize((W, H), Image.LANCZOS).convert('RGBA'))
S = Image.new('RGBA', (W * N, H)); [S.paste(q, (i * W, 0)) for i, q in enumerate(R)]; S.save(O + '/drapeau.webp', quality=90, method=6)
Z = Image.new('RGB', (W * 5, H * 2), tuple(int(v) for v in sky)); [Z.paste(R[i * 4], (i % 5 * W, i // 5 * H), R[i * 4]) for i in range(10)]; Z.resize((1600, 864), Image.LANCZOS).save(O + '/planche.png'); print(os.path.getsize(O + '/drapeau.webp'))
