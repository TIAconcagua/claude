"""Simulacoes S1-S4 - Apto 301 a 701 (Ondinas T6), base R08. Perimetro inalterado em todas."""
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

SC = [
    dict(id='P1', X=6.50, kit='U_LAV', ear='closet', title='P1 — braço vira armário do dormitório',
         pros='dormitório 14,2 m² com 4,65 m de armário; living máximo', cons='lava-seca na bancada da cozinha'),
    dict(id='P2', X=6.50, kit='U_LAV', ear='rouparia', title='P2 — braço vira rouparia/depósito do hall',
         pros='guarda volumes (malas, aspirador, roupa de cama); dormitório retangular', cons='dormitório fica com 12,0 m²'),
    dict(id='P3', X=6.50, kit='U_LAV', ear='bwc', title='P3 — braço amplia o banheiro social',
         pros='banheiro social com bancada dupla e área seca; funciona como lavabo', cons='mexe em área molhada (validar hidráulica)'),
    dict(id='P4', X=6.90, kit='U_LAV', ear='split', title='P4 — suíte folgada + braço dividido (armário + rouparia)',
         pros='suíte 15,0 m² com armário 2,40; dormitório ganha 1 m de armário; hall com rouparia', cons='living 27,5 m² (1,1 m² a menos)'),
    dict(id='P5', X=6.90, kit='LONG_LAV', ear='closet', title='P5 — suíte folgada + bancada longa 2,15 + dorm. com armário',
         pros='melhor equilíbrio entre quartos e bancada grande', cons='cozinha acessada pelo sul da bancada'),
    dict(id='P6', X=6.50, kit='LONG_LAV', ear='rouparia', title='P6 — living máximo + bancada longa + rouparia',
         pros='maior living e maior bancada; hall com depósito', cons='quartos no mínimo confortável (13,8 e 12,0 m²)'),
]

def build(sc):
    X = sc['X']; Xf = X + 0.15
    demol = [box(7.80, 3.31, 8.22, 5.90), box(6.70, 7.25, 7.00, 8.05)]
    new = [box(X, 2.95, Xf, 6.05), box(X, 5.90, 7.95, 6.05)]
    if sc['ear'] in ('lav', 'rouparia'):
        new.append(box(6.77, 8.25, 6.92, 10.36))
    elif sc['ear'] == 'closet':                      # armario no braco aberto para o dormitorio; fecha a porta antiga
        new.append(box(6.94, 8.20, 7.84, 8.35))
    elif sc['ear'] == 'bwc':                         # braco incorporado ao BWC social
        new += [box(6.77, 8.25, 6.92, 10.36), box(6.94, 8.20, 7.84, 8.35)]
        demol.append(box(7.84, 9.20, 8.25, 10.30))
    elif sc['ear'] == 'split':                       # metade sul rouparia do hall, metade norte armario do dorm
        new += [box(6.77, 8.25, 6.92, 9.40), box(6.92, 9.30, 7.84, 9.40)]
    du = unary_union(demol); keep = W_old.difference(du); nw = unary_union(new)
    W = unary_union([keep, nw]); free = unit.difference(W)
    dorm_b = {'closet': unary_union([box(3, 7.0, 6.77, 10.4), box(6.77, 8.34, 7.9, 10.4)]),
              'split': unary_union([box(3, 7.0, 6.77, 10.4), box(6.77, 9.40, 7.9, 10.4)])}.get(sc['ear'], box(3, 7.0, 6.77, 10.4))
    ar = {'suite': (A(free, box(3, 2, X, 6.92)) + A(free, box(X, 6.05, 7.84, 7.06)))*K['suite'],
          'dorm': A(free, dorm_b)*K['dorm'],
          'living': (A(free, box(Xf, 2, 13.3, 5.9)) + A(free, box(7.95, 5.9, 13.3, 9.1)))*K['living'],
          'lav': 0.0, 'bwc': 3.25 + (A(free, box(6.92, 8.35, 7.95, 10.4)) if sc['ear'] == 'bwc' else 0.0),
          'roup': {'rouparia': A(free, box(6.92, 8.2, 7.84, 10.4)), 'split': A(free, box(6.92, 8.2, 7.84, 9.30))}.get(sc['ear'], 0.0)}
    g_s = Lj*(X-J['a'][0])/dxj; g_l = 4.70 + Lj*(J['b'][0]-Xf)/dxj
    return dict(keep=keep, new=nw, dem=unary_union([W_old.intersection(du), fridge_wall]), free=free, ar=ar, gs=g_s, gl=g_l, dorm_b=dorm_b)

def draw(ax, sc, g):
    X = sc['X']; Xf = X + 0.15
    ax.imshow(img, cmap='gray', extent=[0, img.shape[1]/100, 0, img.shape[0]/100], alpha=0.26, zorder=0, vmin=0, vmax=255)
    def fill(gg, **kw):
        for p in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
            if p.area < 1e-5: continue
            ax.add_patch(MPoly(np.asarray(p.exterior.coords), closed=True, **kw))
            for h in p.interiors:
                ax.add_patch(MPoly(np.asarray(h.coords), closed=True, fc='white', ec='none', zorder=kw.get('zorder', 1)+0.01))
    fr = g['free']
    fill(fr, fc='white', ec='none', zorder=1)
    zone = lambda gg, c: fill(fr.intersection(gg), fc=c, ec='none', alpha=0.6, zorder=1.5)
    zone(unary_union([box(3, 2, X, 6.92), box(X, 6.05, 7.84, 7.06), g['dorm_b']]), '#ece6f7')
    zone(box(6.92, 7.07, 7.84, 8.2), '#fff2cc')
    if sc['ear'] == 'rouparia': zone(box(6.92, 8.2, 7.84, 10.4), '#fde9d9')
    if sc['ear'] == 'split': zone(box(6.92, 8.2, 7.84, 9.30), '#fde9d9')
    if sc['ear'] == 'bwc': zone(box(6.92, 8.35, 7.95, 10.4), '#dceef7')
    fill(g['keep'], fc='#3a3a3a', ec='#222', lw=0.5, zorder=5)
    fill(g['new'], fc='#d9412b', ec='#8f1d0f', lw=0.7, hatch='////', zorder=6)
    fill(g['dem'], fc='none', ec='#f08c00', lw=1.1, ls='--', hatch='xx', zorder=6)

    def rect(x0, y0, x1, y1, ec='#5b4a32', fc='#efe7da', lw=0.8, z=3, r=0.0):
        if r: ax.add_patch(FancyBboxPatch((x0+r, y0+r), x1-x0-2*r, y1-y0-2*r, boxstyle=f'round,pad={r}', fc=fc, ec=ec, lw=lw, zorder=z))
        else: ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc=fc, ec=ec, lw=lw, zorder=z))
    def door(hx, hy, w, start, sweep):
        a = math.radians(start)
        ax.plot([hx, hx+w*math.cos(a)], [hy, hy+w*math.sin(a)], color='#1f5f8b', lw=1.3, zorder=4)
        t1, t2 = sorted([start, start+sweep]); ax.add_patch(Arc((hx, hy), 2*w, 2*w, theta1=t1, theta2=t2, color='#1f5f8b', lw=0.7, zorder=4))
    def glass(a, b, c): ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=3.0, solid_capstyle='butt', zorder=7)
    def tag(x, y, t, fs=6.5, c='#4a3b28', rot=0): ax.text(x, y, t, ha='center', va='center', fontsize=fs, color=c, zorder=8, rotation=rot)
    def dim(p, q, t, off=(0, 0), fs=7):
        ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle='<->', color='#c2185b', lw=0.8, shrinkA=0, shrinkB=0), zorder=10)
        ax.text((p[0]+q[0])/2+off[0], (p[1]+q[1])/2+off[1], t, color='#c2185b', fontsize=fs, ha='center', va='center', zorder=10,
                bbox=dict(fc='white', ec='none', pad=0.4, alpha=0.9))
    kit = dict(ec='#34515e', fc='#dfe7ec')

    glass(d['open']['PJ1']['a'], d['open']['PJ1']['b'], '#0a84ff'); glass((Xf, ya(Xf)), J['b'], '#0a84ff')
    glass(J['a'], (X, ya(X)), '#7a5cff'); glass(d['open']['PJ2']['a'], d['open']['PJ2']['b'], '#7a5cff')

    # ---- SUITE: cabeceira na parede nova ----
    rect(X-1.98, 3.58, X, 5.16, fc='#f3efe8'); rect(X-0.22, 3.66, X, 5.08, fc='#d8cbb5')
    rect(X-0.45, 3.12, X, 3.55, fc='#e2d6c2'); rect(X-0.45, 5.19, X, 5.62, fc='#e2d6c2')
    wl = min(X-0.05, 6.85) - 4.45
    rect(4.45, 6.30, 4.45+wl, 6.90); tag(4.45+wl/2, 6.60, f'armário {wl:.2f}'.replace('.', ','))
    rect(3.45, 2.70, 4.65, 3.12)
    door(7.80, 7.06, 0.73, 270, -90)
    dim((3.13, 4.15), (X-1.98, 4.15), f'{X-1.98-3.13:.2f}'.replace('.', ','), off=(0, 0.12))
    # ---- DORMITORIO ----
    rect(4.20, 8.45, 5.58, 10.33, fc='#f3efe8'); rect(4.20, 10.10, 5.58, 10.33, fc='#d8cbb5')
    rect(3.72, 9.85, 4.17, 10.33, fc='#e2d6c2'); rect(5.61, 9.85, 6.06, 10.33, fc='#e2d6c2')
    rect(3.15, 7.08, 5.90, 7.68); tag(4.52, 7.38, 'armário 2,75')
    door(6.77, 8.05, 0.80, 180, 90)
    sl = lambda y: [ax.plot([xx, xx+0.46], [y + (0.03 if xx > 7 else 0)]*2, color='#1f5f8b', lw=2.0, zorder=6) for xx in (6.95, 7.38)]
    if sc['ear'] in ('rouparia', 'bwc', 'split'):
        rect(6.22, 8.55, 6.77, 9.85); tag(6.50, 9.20, 'escrivaninha', 6, rot=90)
    if sc['ear'] == 'closet':
        rect(7.24, 8.40, 7.84, 10.33); tag(7.54, 9.35, 'armário 1,90', 6, rot=90)
        rect(6.25, 9.30, 6.92, 9.85); tag(6.58, 9.57, 'mesa', 6)
    elif sc['ear'] == 'rouparia':
        rect(7.42, 8.40, 7.84, 10.33, fc='#f6dcc6'); rect(6.94, 9.90, 7.42, 10.33, fc='#f6dcc6')
        tag(7.18, 9.20, 'ROUPARIA\n/ DEPÓSITO', 6.5, rot=90); sl(8.22)
    elif sc['ear'] == 'split':
        rect(7.24, 9.42, 7.84, 10.33); tag(7.54, 9.88, 'armário', 6, rot=90)
        rect(7.42, 8.40, 7.84, 9.28, fc='#f6dcc6'); tag(7.15, 8.82, 'roupa-\nria', 6); sl(8.22)
        ax.plot([6.80, 6.80], [9.45, 10.30], color='#5b4a32', lw=0.6, ls=':', zorder=4)
    elif sc['ear'] == 'bwc':
        rect(6.94, 9.25, 7.50, 10.33, fc='#dfe7ec', ec='#34515e')
        for yy in (9.55, 10.03): ax.add_patch(Circle((7.22, yy), 0.17, fc='white', ec='#34515e', zorder=4))
        tag(7.70, 9.75, 'bancada\n2 cubas', 6, rot=90); ax.text(7.40, 8.75, 'BWC\nampliado', ha='center', fontsize=6.5, fontweight='bold', zorder=9)
    ax.text(7.38, 7.62, 'hall\níntimo', ha='center', va='center', fontsize=6.5, zorder=9)
    # ---- ESTAR (TV na parede nova) ----
    rect(Xf, 3.85, Xf+0.30, 5.85, fc='#e9dfcf'); ax.plot([Xf+0.05]*2, [4.25, 5.45], color='k', lw=2.6, zorder=5)
    sofa_f = Xf + 1.60
    rect(Xf+0.60, 3.65, sofa_f+1.15, 6.05, fc='#f6f2ea', ec='#b9ab92', lw=0.5, z=2)
    rect(Xf+0.80, 4.35, Xf+1.30, 5.35, fc='#e9dfcf', r=0.04)
    rect(sofa_f, 3.85, sofa_f+0.90, 5.85, fc='#efe9df', r=0.06); rect(sofa_f+0.65, 4.0, sofa_f+0.90, 5.70, fc='#e2d9c8', lw=0.5)
    # ---- JANTAR (posicao R08) ----
    rect(8.95, 6.80, 10.15, 7.60, fc='#e9dfcf')
    for cx in (9.25, 9.85):
        rect(cx-0.21, 7.63, cx+0.21, 8.03, fc='#ebe4d7', r=0.04); rect(cx-0.21, 6.37, cx+0.21, 6.77, fc='#ebe4d7', r=0.04)
    # ---- COZINHA ----
    if sc['kit'] in ('U', 'U_LAV'):
        rect(11.13, 4.85, 11.78, 6.60, lw=1.0, **kit); rect(10.83, 4.85, 11.13, 6.60, fc='#cfdbe2', ec='#34515e', lw=0.4)
        tag(11.46, 5.72, 'bancada 1,75', 6.5, c='#203a45', rot=90)
        for yy in (5.15, 5.72, 6.29): ax.add_patch(Circle((10.62, yy), 0.17, fc='#ebe4d7', ec='#5b4a32', zorder=3))
        rect(11.85, 6.85, 12.60, 7.49, fc='#c9d6de', ec='#34515e'); tag(12.22, 7.17, 'gel.', 6.5, c='#203a45')
        rect(12.60, 6.85, 13.28, 7.49, fc='#d3dde3', ec='#34515e'); tag(12.94, 7.17, 'forno', 6, c='#203a45')
        rect(12.68, 5.06, 13.28, 6.85, **kit)
        rect(12.75, 5.15, 13.20, 5.70, fc='#2d2d2d', ec='#2d2d2d', z=4)
        rect(12.78, 5.85, 13.18, 6.30, fc='#b9c3c9', ec='#34515e', z=4)
        if sc['kit'] == 'U_LAV':
            ax.add_patch(Circle((12.98, 6.58), 0.20, fc='#ffffff', ec='#34515e', zorder=4)); tag(12.45, 6.58, 'lava-seca', 5.5, c='#203a45', rot=90)
        dim((11.45, 6.60), (11.45, 7.49), '0,89', off=(0.2, 0), fs=6.5)
        dim((11.78, 5.95), (12.68, 5.95), '0,90', off=(0, 0.12), fs=6.5)
    if sc['kit'] in ('LONG', 'LONG_LAV'):   # LONG: geladeira na ponta norte da linha da bancada
        rect(11.10, 6.74, 11.80, 7.49, fc='#c9d6de', ec='#34515e'); tag(11.45, 7.12, 'gel.', 6.5, c='#203a45')
        rect(11.15, 4.60, 11.80, 6.74, lw=1.0, **kit); rect(10.85, 4.60, 11.15, 6.20, fc='#cfdbe2', ec='#34515e', lw=0.4)
        tag(11.48, 5.60, 'bancada 2,15', 6.5, c='#203a45', rot=90)
        for yy in (4.90, 5.45, 6.00): ax.add_patch(Circle((10.64, yy), 0.17, fc='#ebe4d7', ec='#5b4a32', zorder=3))
        rect(11.85, 6.89, 12.45, 7.49, fc='#d3dde3', ec='#34515e'); tag(12.15, 7.19, 'forno', 6, c='#203a45')
        rect(12.45, 6.89, 13.28, 7.49, fc='#d3dde3', ec='#34515e'); tag(12.86, 7.19, 'despensa', 6, c='#203a45')
        rect(12.68, 5.06, 13.28, 6.89, **kit)
        rect(12.75, 5.15, 13.20, 5.70, fc='#2d2d2d', ec='#2d2d2d', z=4); rect(12.78, 5.85, 13.18, 6.30, fc='#b9c3c9', ec='#34515e', z=4)
        if sc['kit'] == 'LONG_LAV':
            ax.add_patch(Circle((12.98, 6.60), 0.20, fc='#ffffff', ec='#34515e', zorder=4)); tag(12.45, 6.60, 'lava-seca', 5.5, c='#203a45', rot=90)
        dim((11.80, 5.90), (12.68, 5.90), '0,88', off=(0, 0.12), fs=6.5)
        dim((10.15, 7.0), (10.85, 7.0), '0,70', off=(0, 0.12), fs=6.5)
        dim((11.45, 4.60), (11.45, 3.73), '0,87', off=(0.2, 0), fs=6.5)
    door(11.57, 9.06, 0.74, 270, -90)
    dim((sofa_f+0.90, 5.0), (10.45, 5.0), f'{10.45-sofa_f-0.90:.2f}'.replace('.', ','), off=(0, 0.12), fs=6.5)
    ar = g['ar']
    def lab(x, y, t, a, fs=9):
        ax.text(x, y, t, ha='center', fontsize=fs, fontweight='bold', zorder=9)
        ax.text(x, y-0.32, f'{a:.2f} m²'.replace('.', ','), ha='center', fontsize=fs-1, zorder=9)
    lab(3.90, 4.75, 'SUÍTE', ar['suite']); lab(4.55, 8.05, 'DORM.', ar['dorm']); lab(9.85, 4.30, 'LIVING', ar['living'], 10)
    ax.set_xlim(2.9, 13.5); ax.set_ylim(2.4, 10.45); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(sc['title'], fontsize=12.5, fontweight='bold', loc='left')
    ax.text(0.0, -0.02, '+ ' + sc['pros'] + '\n– ' + sc['cons'], transform=ax.transAxes, fontsize=9.5, va='top', color='#333')

G = [build(s) for s in SC]
fig = plt.figure(figsize=(33, 22), dpi=95)
gs = fig.add_gridspec(3, 3, height_ratios=[1, 1, 0.45], hspace=0.17, wspace=0.03)
for i, (s, g) in enumerate(zip(SC, G)):
    draw(fig.add_subplot(gs[i // 3, i % 3]), s, g)
tb = fig.add_subplot(gs[2, :]); tb.axis('off')
rows = [['', 'R08'] + [s['id'] for s in SC],
        ['Living + jantar + cozinha (m²)', '24,86'] + [f"{g['ar']['living']:.2f}" for g in G],
        ['Suíte (m²)', '17,82'] + [f"{g['ar']['suite']:.2f}" for g in G],
        ['Dormitório (m²)', '14,40'] + [f"{g['ar']['dorm']:.2f}" for g in G],
        ['Uso do antigo braço', 'dormitório'] + [{'closet': 'armário do dormitório', 'rouparia': 'rouparia', 'bwc': 'BWC social', 'split': 'armário + rouparia'}[s['ear']] for s in SC],
        ['BWC social (m²)', '3,25'] + [f"{g['ar']['bwc']:.2f}" for g in G],
        ['Vidro do living / da suíte, fachada sul (m)', '4,70 / 2,20'] + [f"{g['gl']:.2f} / {g['gs']:.2f}" for g in G],
        ['Bancada da cozinha (m)', '—'] + ['2,15' if 'LONG' in s['kit'] else '1,75' for s in SC],
        ['Lava-seca', '—'] + ['na cozinha' for s in SC]]
rows = [[c.replace('.', ',') for c in r] for r in rows]
t = tb.table(cellText=rows, loc='upper center', cellLoc='center', colWidths=[0.24, 0.09, 0.105, 0.105, 0.105, 0.105, 0.105, 0.105])
t.auto_set_font_size(False); t.set_fontsize(12); t.scale(1, 2.0)
for (r, c), ce in t.get_celld().items():
    ce.set_edgecolor('#999')
    if r == 0 or c == 0: ce.set_text_props(fontweight='bold')
fig.suptitle('Ondinas T6 — Apto 301 a 701 — plantas P1 a P6 sem lavanderia separada  (base R08 · PERÍMETRO INALTERADO em todas · '
             'portas dos quartos sempre pelo hall íntimo · ESTUDO, não é projeto aprovado)', fontsize=14, fontweight='bold', x=0.02, ha='left', y=0.995)
fig.legend(handles=[Patch(fc='#3a3a3a', label='parede mantida'), Patch(fc='#d9412b', hatch='////', label='parede nova'),
                    Patch(fc='none', ec='#f08c00', ls='--', hatch='xx', label='parede removida'),
                    Patch(fc='#ece6f7', label='quartos'), Patch(fc='#fff2cc', label='hall íntimo'), Patch(fc='#fde9d9', label='rouparia'), Patch(fc='#dceef7', label='BWC ampliado'),
                    Line2D([0], [0], color='#0a84ff', lw=3, label='vidro do living'), Line2D([0], [0], color='#7a5cff', lw=3, label='vidro dos quartos'),
                    Line2D([0], [0], color='#c2185b', lw=1, label='distância livre (m)')],
           loc='upper center', ncol=10, fontsize=11, bbox_to_anchor=(0.5, 0.975), frameon=False)
plt.savefig('/home/user/claude/ondinas_T6/09_plantas_P1-P6_sem_lavanderia.png', bbox_inches='tight', pad_inches=0.2)
for s, g in zip(SC, G): print(s['id'], {k: round(v, 2) for k, v in g['ar'].items()}, round(g['gl'], 2), round(g['gs'], 2))
