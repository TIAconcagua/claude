"""Solucoes Q1/Q2 - Apto 301 a 701 (Ondinas T6), base R08. Perimetro inalterado.
- parede da TV reta e continua (sem recorte); hall intimo vira corredor L-O com as portas frente a frente
- antigo 'braco' do dormitorio vira armario do dormitorio (sem lavanderia; lava-seca na cozinha)
- cozinha: geladeira + cuba + lava-seca na parede de divisa; ILHA com cooktop; corredor da cozinha 1,00
- jantar em 'canto alemao' (banco fixo na parede do BWC social) liberando a circulacao principal"""
import json, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle, Arc, Circle, FancyBboxPatch, Patch
from matplotlib.lines import Line2D
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from PIL import Image

d = json.load(open('scene.json'))
W_old = unary_union([Polygon(w['ext']) for w in d['walls']])
fridge_wall = box(10.55, 7.49, 11.57, 7.69)
unit = Polygon([(3.03,2.47),(5.70,2.89),(7.86,3.26),(8.21,3.30),(12.82,4.04),(13.30,4.10),(13.30,7.70),(11.8,7.70),
                (11.8,8.9),(8.15,8.9),(8.15,8.07),(7.85,8.07),(7.85,10.34),(3.05,10.34),(3.05,7.06),(4.40,7.06),(4.40,5.40),(3.03,5.40)])
free_old = unit.difference(W_old)
A = lambda f, b: f.intersection(b).area
ref_old = {'suite': A(free_old, box(3,2,7.9,6.92)), 'dorm': A(free_old, box(3,7.0,7.9,10.4)) - A(free_old, box(6.94,7.07,7.85,8.2)),
           'living': A(free_old, box(7.9,2,13.3,9.1))}
K = {kk: v/ref_old[kk] for kk, v in {'suite': 17.82, 'dorm': 14.40, 'living': 24.86}.items()}
J = d['open']['J02']; ya = lambda x: J['a'][1] + (J['b'][1]-J['a'][1])*(x-J['a'][0])/(J['b'][0]-J['a'][0])
Lj = math.hypot(J['b'][0]-J['a'][0], J['b'][1]-J['a'][1]); dxj = J['b'][0]-J['a'][0]
img = np.asarray(Image.open('plan_1cm.png').convert('L'))

QS = [dict(id='Q2', X=6.50, title='Q2 revisada — rouparia no hall · bancada orgânica até a entrada · sofá 1,80 · mesa redonda')]

def build(q):
    X = q['X']; Xf = X + 0.15; c0 = X - 1.00          # corredor intimo x c0..7,85 / y 7,06..7,96
    demol = [box(7.80, 3.31, 8.22, 7.12), box(6.70, 7.08, 7.10, 8.30), box(X-0.85, 6.84, X-0.05, 7.10)]
    new = [box(X, 2.95, Xf, 7.06), box(Xf-0.01, 6.90, 8.13, 7.06),
           box(c0-0.15, 7.96, X-0.85, 8.11), box(X-0.05, 7.96, X+0.05, 8.81), box(c0-0.15, 7.06, c0, 8.11),
           box(X-0.05, 8.71, 7.85, 8.81)]
    du = unary_union(demol); keep = W_old.difference(du); nw = unary_union(new)
    W = unary_union([keep, nw]); free = unit.difference(W)
    dorm_b = unary_union([box(3, 7.0, c0-0.15, 10.4), box(3, 8.10, X+0.05, 10.4), box(3, 8.81, 7.9, 10.4)])
    ar = {'suite': A(free, box(3, 2, X, 6.92))*K['suite'], 'dorm': A(free, dorm_b)*K['dorm'],
          'living': (A(free, box(Xf, 2, 13.3, 6.9)) + A(free, box(7.86, 6.9, 13.3, 9.1)))*K['living'],
          'corr': A(free, box(c0, 7.06, 7.86, 7.96)), 'roup': A(free, box(X+0.05, 7.96, 7.85, 8.71))}
    return dict(X=X, Xf=Xf, c0=c0, keep=keep, new=nw, dem=unary_union([W_old.intersection(du), fridge_wall]), free=free,
                ar=ar, dorm_b=dorm_b, gs=Lj*(X-J['a'][0])/dxj, gl=4.70 + Lj*(J['b'][0]-Xf)/dxj)

def draw(ax, q, g):
    X, Xf, c0 = g['X'], g['Xf'], g['c0']
    ax.imshow(img, cmap='gray', extent=[0, img.shape[1]/100, 0, img.shape[0]/100], alpha=0.26, zorder=0, vmin=0, vmax=255)
    def fill(gg, **kw):
        for p in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
            if p.area < 1e-5: continue
            ax.add_patch(MPoly(np.asarray(p.exterior.coords), closed=True, **kw))
            for h in p.interiors:
                ax.add_patch(MPoly(np.asarray(h.coords), closed=True, fc='white', ec='none', zorder=kw.get('zorder', 1)+0.01))
    fr = g['free']; fill(fr, fc='white', ec='none', zorder=1)
    zone = lambda gg, c: fill(fr.intersection(gg), fc=c, ec='none', alpha=0.6, zorder=1.5)
    zone(unary_union([box(3, 2, X, 6.92), g['dorm_b']]), '#ece6f7'); zone(box(c0, 7.06, 7.86, 7.96), '#fff2cc'); zone(box(X+0.05, 7.96, 7.85, 8.71), '#fde9d9')
    zone(box(10.6, 4.7, 13.3, 7.49), '#e9f0f4')
    fill(g['keep'], fc='#3a3a3a', ec='#222', lw=0.5, zorder=5)
    fill(g['new'], fc='#d9412b', ec='#8f1d0f', lw=0.7, hatch='////', zorder=6)
    fill(g['dem'], fc='none', ec='#f08c00', lw=1.1, ls='--', hatch='xx', zorder=2.5)
    def rect(x0, y0, x1, y1, ec='#5b4a32', fc='#efe7da', lw=0.8, z=3, r=0.0):
        if r: ax.add_patch(FancyBboxPatch((x0+r, y0+r), x1-x0-2*r, y1-y0-2*r, boxstyle=f'round,pad={r}', fc=fc, ec=ec, lw=lw, zorder=z))
        else: ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc=fc, ec=ec, lw=lw, zorder=z))
    def door(hx, hy, w, start, sweep):
        a = math.radians(start)
        ax.plot([hx, hx+w*math.cos(a)], [hy, hy+w*math.sin(a)], color='#1f5f8b', lw=1.4, zorder=4)
        t1, t2 = sorted([start, start+sweep]); ax.add_patch(Arc((hx, hy), 2*w, 2*w, theta1=t1, theta2=t2, color='#1f5f8b', lw=0.7, zorder=4))
    def glass(a, b, c): ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=3.2, solid_capstyle='butt', zorder=7)
    def tag(x, y, t, fs=7, c='#4a3b28', rot=0, b=False):
        ax.text(x, y, t, ha='center', va='center', fontsize=fs, color=c, zorder=8, rotation=rot, fontweight='bold' if b else 'normal')
    def dim(p, q_, t, off=(0, 0), fs=7.5):
        ax.annotate('', xy=q_, xytext=p, arrowprops=dict(arrowstyle='<->', color='#c2185b', lw=0.85, shrinkA=0, shrinkB=0), zorder=10)
        ax.text((p[0]+q_[0])/2+off[0], (p[1]+q_[1])/2+off[1], t, color='#c2185b', fontsize=fs, ha='center', va='center', zorder=10,
                bbox=dict(fc='white', ec='none', pad=0.4, alpha=0.9))
    kit = dict(ec='#34515e', fc='#dfe7ec'); f2 = lambda v: f'{v:.2f}'.replace('.', ',')

    glass(d['open']['PJ1']['a'], d['open']['PJ1']['b'], '#0a84ff'); glass((Xf, ya(Xf)), J['b'], '#0a84ff')
    glass(J['a'], (X, ya(X)), '#7a5cff'); glass(d['open']['PJ2']['a'], d['open']['PJ2']['b'], '#7a5cff')

    # ---------- SUITE ----------
    rect(X-1.98, 3.58, X, 5.16, fc='#f3efe8'); rect(X-0.22, 3.66, X, 5.08, fc='#d8cbb5'); rect(X-1.88, 3.66, X-1.40, 5.08, fc='#ebe4d7', lw=0.5)
    rect(X-0.45, 3.12, X, 3.55, fc='#e2d6c2'); rect(X-0.45, 5.19, X, 5.62, fc='#e2d6c2')
    wl = (X-0.90) - 4.45; rect(4.45, 6.30, X-0.90, 6.90); tag(4.45+wl/2, 6.60, f'armário {f2(wl)}', 6.5)
    rect(3.45, 2.70, 4.65, 3.12); tag(4.05, 2.91, 'estudo', 6)
    door(X-0.05, 6.90, 0.80, 270, -90)
    dim((3.13, 4.15), (X-1.98, 4.15), f2(X-1.98-3.13), off=(0, 0.13))
    dim((4.70, 5.16), (4.70, 6.30), f2(6.30-5.16), off=(0.2, 0), fs=7)
    # ---------- CORREDOR + DORMITORIO ----------
    door(X-0.05, 8.11, 0.80, 90, 90)
    tag(7.48, 7.51, 'hall\níntimo', 6.5)
    rect(4.20, 8.45, 5.58, 10.33, fc='#f3efe8'); rect(4.20, 10.10, 5.58, 10.33, fc='#d8cbb5')
    rect(3.72, 9.85, 4.17, 10.33, fc='#e2d6c2'); rect(5.61, 9.85, 6.06, 10.33, fc='#e2d6c2')
    dwl = (c0-0.20) - 3.15; rect(3.15, 7.08, c0-0.20, 7.68); tag(3.15+dwl/2, 7.38, f'armário {f2(dwl)}', 6.5)
    rect(7.24, 8.83, 7.84, 10.33); tag(7.54, 9.58, 'armário 1,50 (fundos)', 6.5, rot=90)
    rect(6.50, 8.83, 7.20, 9.35); tag(6.85, 9.09, 'escrivaninha', 6)
    rect(X+0.07, 8.10, 7.83, 8.69, fc='#f6dcc6'); tag((X+7.9)/2, 8.40, 'ROUPARIA 1,30', 7, b=True)
    for xx in (X+0.08, X+0.72): ax.plot([xx, xx+0.62], [7.99 + (0.03 if xx > X+0.5 else 0)]*2, color='#1f5f8b', lw=2.2, zorder=6)
    # ---------- ESTAR (parede da TV reta) ----------
    rect(Xf, 4.05, Xf+0.40, 6.45, fc='#e9dfcf'); ax.plot([Xf+0.06]*2, [4.55, 5.95], color='k', lw=3.0, zorder=5)
    sf = Xf + 1.90; sb = sf + 0.95; sl = 1.80; sy0 = 5.25 - sl/2
    rect(Xf+0.70, sy0-0.15, sb+0.15, sy0+sl+0.15, fc='#f6f2ea', ec='#b9ab92', lw=0.5, z=2)
    rect(Xf+0.95, 4.70, Xf+1.55, 5.80, fc='#e9dfcf', r=0.04)
    rect(sf, sy0, sb, sy0+sl, fc='#efe9df', r=0.06); rect(sb-0.25, sy0+0.15, sb, sy0+sl-0.15, fc='#e2d9c8', lw=0.5)
    tag(sf+0.35, 5.25, f'sofá {f2(sl)}', 7.5, rot=90)
    if q['id'] == 'Q2':
        ax.add_patch(Circle((Xf+1.20, 6.35), 0.36, fc='#efe9df', ec='#5b4a32', zorder=3)); tag(Xf+1.20, 6.35, 'poltrona', 5.5)
    # ---------- JANTAR canto alemao ----------
    TX, TY = 9.50, 7.95
    for a in (45, 135, 225, 315):
        cx, cy = TX+0.62*math.cos(math.radians(a)), TY+0.62*math.sin(math.radians(a))
        ax.add_patch(Circle((cx, cy), 0.22, fc='#ebe4d7', ec='#5b4a32', zorder=3))
    ax.add_patch(Circle((TX, TY), 0.45, fc='#e9dfcf', ec='#5b4a32', lw=0.9, zorder=3.5)); tag(TX, TY, 'mesa\nØ 0,90', 6.5)
    ax.add_patch(Circle((TX, TY), 0.95, fc='none', ec='#b9ab92', lw=0.5, ls=':', zorder=2))
    # ---------- COZINHA ----------
    P = np.array([(11.68,4.95),(11.68,5.6),(11.68,6.5),(11.68,7.49),(11.20,7.49),(10.98,7.25),(10.80,6.70),(10.62,6.00),
                  (10.60,5.30),(10.70,4.85),(11.05,4.78),(11.68,4.80)])
    for _ in range(4):
        Q = []
        for i in range(len(P)):
            p0, p1 = P[i], P[(i+1) % len(P)]; Q += [0.75*p0+0.25*p1, 0.25*p0+0.75*p1]
        P = np.array(Q)
    org = unary_union([Polygon(P), box(11.40, 7.10, 11.68, 7.49), box(11.40, 4.85, 11.68, 6.9)])
    ax.add_patch(MPoly(np.asarray(org.exterior.coords), closed=True, fc='#dfe7ec', ec='#34515e', lw=1.2, zorder=3))
    ax.plot([11.08, 11.08], [5.0, 7.2], color='#34515e', lw=0.4, ls=':', zorder=4)   # limite gavetas/tampo
    rect(11.05, 5.35, 11.62, 6.00, fc='#2d2d2d', ec='#2d2d2d', z=4)
    ax.add_patch(Rectangle((11.00, 5.25), 0.68, 0.85, fc='none', ec='#34515e', lw=0.6, ls=':', zorder=5))
    tag(11.36, 6.55, 'BANCADA\nORGÂNICA\n≈ 2,70 m', 6.5, c='#203a45', b=True); tag(11.36, 5.15, 'cooktop', 6, c='#203a45')
    tag(10.86, 7.05, 'apoio\nchaves', 5.5, c='#203a45')
    rect(12.68, 5.06, 13.28, 6.72, **kit)
    rect(12.68, 6.74, 13.28, 7.49, fc='#c9d6de', ec='#34515e'); tag(12.98, 7.12, 'gela-\ndeira', 6, c='#203a45')
    ax.plot([12.68, 12.10], [6.76, 6.95], color='#1f5f8b', lw=1.0, ls='--', zorder=4)                          # porta da geladeira aberta
    rect(12.78, 5.95, 13.18, 6.55, fc='#b9c3c9', ec='#34515e', z=4); tag(12.50, 6.25, 'cuba', 6, c='#203a45', rot=90)
    ax.add_patch(Circle((12.98, 5.45), 0.22, fc='white', ec='#34515e', zorder=4)); tag(12.50, 5.45, 'lava-seca', 6, c='#203a45', rot=90)
    door(11.57, 9.06, 0.74, 270, -90); tag(11.20, 8.12, 'entrada', 7)
    # ---------- cotas ----------
    dim((Xf+0.40, 5.25), (Xf+0.95, 5.25), '0,55', off=(0, 0.13), fs=6.5)
    dim((Xf+1.55, 5.25), (sf, 5.25), '0,35', off=(0, -0.13), fs=6.5)
    dim((Xf+0.06, 6.62), (sf+0.45, 6.62), f'TV → sofá {f2(sf+0.45-Xf-0.06)}', off=(0, 0.13), fs=7)
    dim((sb, 5.6), (10.61, 5.6), f2(10.61-sb), off=(0, 0.13))
    dim((11.68, 4.95), (12.68, 4.95), 'cozinha 1,00', off=(0, -0.13))
    dim((9.0, sy0+sl), (9.0, 7.30), f'circulação {f2(7.30-sy0-sl)}', off=(0.55, 0), fs=7)
    dim((10.12, 7.62), (10.95, 7.62), '0,83', off=(0, 0.13), fs=7); dim((11.2, 7.49), (11.2, 8.32), '0,83', off=(0.2, 0), fs=7)
    dim((11.3, 4.79), (11.3, 3.80), '0,99', off=(0.2, 0), fs=7)
    ar = g['ar']
    def lab(x, y, t, a, fs=11):
        ax.text(x, y, t, ha='center', fontsize=fs, fontweight='bold', zorder=9)
        ax.text(x, y-0.33, f'{f2(a)} m²', ha='center', fontsize=fs-1.5, zorder=9)
    lab(3.95, 4.80, 'SUÍTE', ar['suite']); lab(4.70, 8.15, 'DORMITÓRIO', ar['dorm']); lab(10.35, 4.20, 'LIVING', ar['living'], 11)
    ax.set_xlim(2.9, 13.5); ax.set_ylim(2.4, 10.45); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(q['title'], fontsize=14, fontweight='bold', loc='left')

G = [build(q) for q in QS]
fig = plt.figure(figsize=(26, 15), dpi=110)
gs = fig.add_gridspec(2, 2, width_ratios=[1.55, 1], height_ratios=[1, 0.55], hspace=0.04, wspace=0.03)
draw(fig.add_subplot(gs[:, 0]), QS[0], G[0])
tb = fig.add_subplot(gs[1, 1]); tb.axis('off')
rows = [['', 'R08', 'Q2 revisada'],
        ['Living + jantar + cozinha (m²)', '24,86'] + [f"{g['ar']['living']:.2f}" for g in G],
        ['Suíte (m²)', '17,82'] + [f"{g['ar']['suite']:.2f}" for g in G],
        ['Dormitório (m²)', '14,40'] + [f"{g['ar']['dorm']:.2f}" for g in G],
        ['Rouparia no hall (m²)', '—'] + [f"{g['ar']['roup']:.2f}" for g in G],
        ['Armário suíte / dormitório (m)', '—', '1,15 / 2,15 + 1,50'],
        ['Sofá (m)', '—', '1,80'],
        ['Vidro do living / da suíte, fachada sul (m)', '4,70 / 2,20'] + [f"{g['gl']:.2f} / {g['gs']:.2f}" for g in G],
        ['Mesa de jantar', '1,20 × 0,80 · 4 lug.', 'redonda Ø 0,90 · 4 lug.']]
t = tb.table(cellText=[[c.replace('.', ',') for c in r] for r in rows], loc='upper center', cellLoc='center', colWidths=[0.48, 0.24, 0.28])
t.auto_set_font_size(False); t.set_fontsize(12); t.scale(1, 2.0)
for (r, c), ce in t.get_celld().items():
    ce.set_edgecolor('#999')
    if r == 0 or c == 0: ce.set_text_props(fontweight='bold')
tx = fig.add_subplot(gs[0, 1]); tx.axis('off')
tx.text(0.0, 0.92,
        'O QUE MUDOU NA Q2\n\n'
        '• Rouparia de 1,30 m na frente do antigo braço, com portas\n'
        '   de correr para o hall íntimo. Nos fundos, armário de 1,50 m\n'
        '   do dormitório (além do armário de 2,15 m).\n\n'
        '• Bancada orgânica contínua da sacada até a entrada (≈ 2,70 m):\n'
        '   lado da cozinha reto (gavetas, cooktop), lado da sala curvo.\n'
        '   A ponta junto à porta vira apoio de chaves/bolsa.\n'
        '   A cozinha passa a ser acessada pelo sul, junto à sacada (0,99 m).\n\n'
        '• Sofá de 1,80 m + poltrona; passagem até a bancada de 1,11 m.\n\n'
        '• Mesa redonda Ø 0,90 com 4 cadeiras, no lugar do canto alemão;\n'
        '   0,83 m entre as cadeiras e a ponta da bancada (caminho da entrada).',
        fontsize=12.5, va='top', linespacing=1.45)
fig.suptitle('Ondinas T6 — Apto 301 a 701 — Q2 revisada   (base R08 · PERÍMETRO INALTERADO · ESTUDO, não é projeto aprovado)',
             fontsize=15, fontweight='bold', x=0.02, ha='left', y=0.995)
fig.legend(handles=[Patch(fc='#3a3a3a', label='parede mantida'), Patch(fc='#d9412b', hatch='////', label='parede nova'),
                    Patch(fc='none', ec='#f08c00', ls='--', hatch='xx', label='parede removida'), Patch(fc='#ece6f7', label='quartos'),
                    Patch(fc='#fff2cc', label='hall íntimo'), Patch(fc='#e9f0f4', label='cozinha'), Patch(fc='#fde9d9', label='rouparia'),
                    Line2D([0], [0], color='#0a84ff', lw=3, label='vidro do living'), Line2D([0], [0], color='#7a5cff', lw=3, label='vidro dos quartos'),
                    Line2D([0], [0], color='#c2185b', lw=1, label='distância livre (m)')],
           loc='upper center', ncol=10, fontsize=11, bbox_to_anchor=(0.5, 0.965), frameon=False)
plt.savefig('/home/user/claude/ondinas_T6/11_Q2_revisada.png', bbox_inches='tight', pad_inches=0.2)
for q, g in zip(QS, G): print(q['id'], {k: round(v, 2) for k, v in g['ar'].items()}, round(g['gl'], 2), round(g['gs'], 2))
