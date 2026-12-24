"""Prancha comparativa: 3 posicoes da parede suite|living, todas com ilha comprida e mesa na posicao da R08.
Perimetro, fachada, pilares, shafts e areas molhadas mantidos."""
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
           'living': A(free_old, box(7.9,2,13.3,9.1)) + A(free_old, box(6.94,7.07,7.85,8.2))}
plan_ref = {'suite': 17.82, 'dorm': 14.40, 'living': 24.86}
J = d['open']['J02']
ya = lambda x: J['a'][1] + (J['b'][1]-J['a'][1])*(x-J['a'][0])/(J['b'][0]-J['a'][0])
Lj = math.hypot(J['b'][0]-J['a'][0], J['b'][1]-J['a'][1]); dxj = J['b'][0]-J['a'][0]

def option(key):
    """retorna dict com paredes demolidas/novas, face da parede (X), corredor e caixas de area"""
    if key == 'A':   # recuo parcial: corredor e portas da R08 mantidos; parede faz um "dente"
        X = 7.05
        demol = [box(7.80, 3.31, 8.22, 5.90)]
        new = [box(6.90, 3.00, 7.05, 6.05), box(6.90, 5.90, 7.95, 6.05)]
        suite_box = [box(3, 2, 6.9, 6.92), box(6.9, 6.05, 7.85, 7.06)]
        dorm_box = [box(3, 7.0, 7.9, 10.4)]; dorm_sub = box(6.94, 7.07, 7.85, 8.2)
        liv_box = [box(7.05, 2, 13.3, 5.9), box(7.95, 5.9, 13.3, 9.1)]
        corr = (6.94, 7.83, 7.07, 8.20); suite_door = None; dorm_door = None
        glass_split = 6.90
        title = 'OPÇÃO A — recuo parcial (corredor da R08 mantido)'
        note = 'menor intervenção: só a metade sul da parede anda 0,95 m;\nsuíte ganha um vestíbulo de entrada; dormitório intocado'
    else:
        X = 7.05 if key == 'B' else 6.65
        w = X - 0.15                     # face oeste da nova parede
        c0 = w - 0.90                    # corredor x c0..w
        demol = [box(7.80, 3.31, 8.22, 7.12), box(6.70, 7.08, 7.10, 8.30), box(c0+0.05, 6.84, w-0.05, 7.10)]
        new = [box(w, 3.00, X, 7.07), box(c0-0.15, 7.06, c0, 8.35), box(c0-0.15, 8.20, c0+0.05, 8.35), box(w-0.05, 8.20, 7.85, 8.35)]
        suite_box = [box(3, 2, w, 6.92)]
        dorm_box = [box(3, 7.0, c0-0.14, 8.36), box(3, 8.34, 7.9, 10.4)]; dorm_sub = None
        liv_box = [box(w+0.05, 2, 13.3, 9.1)]
        corr = (c0, w, 7.07, 8.20); suite_door = (w-0.05, 6.90); dorm_door = (w-0.05, 8.35)
        glass_split = w
        title = ('OPÇÃO B — parede alinhada ao hall íntimo (x 6,90)' if key == 'B'
                 else 'OPÇÃO C — parede máxima (x 6,50)')
        note = ('hall íntimo desloca 0,95 m; portas dos quartos\nnão abrem para a sala' if key == 'B'
                else 'hall íntimo desloca 1,35 m; suíte e dormitório\nficam compactos; living mais generoso')
    demol_u = unary_union(demol); new_u = unary_union(new)
    W = unary_union([W_old.difference(demol_u), new_u])
    free = unit.difference(W)
    ar = {'suite': sum(A(free, b) for b in suite_box),
          'dorm': sum(A(free, b) for b in dorm_box) - (A(free, dorm_sub) if dorm_sub else 0),
          'living': sum(A(free, b) for b in liv_box)}
    ar = {k: ar[k]*plan_ref[k]/ref_old[k] for k in ar}
    return dict(key=key, X=X, W=W, keep=W_old.difference(demol_u), new=new_u,
                demolished=unary_union([W_old.intersection(demol_u), fridge_wall]), free=free, areas=ar, corr=corr,
                suite_door=suite_door, dorm_door=dorm_door, title=title, note=note,
                g_suite=Lj*(glass_split-J['a'][0])/dxj, g_liv=4.70 + Lj*(J['b'][0]-(glass_split+0.15))/dxj)

img = np.asarray(Image.open('plan_1cm.png').convert('L'))

def draw(ax, o):
    ax.imshow(img, cmap='gray', extent=[0, img.shape[1]/100, 0, img.shape[0]/100], alpha=0.28, zorder=0, vmin=0, vmax=255)
    def fill(g, **kw):
        for p in (g.geoms if hasattr(g, 'geoms') else [g]):
            if p.area < 1e-5: continue
            ax.add_patch(MPoly(np.asarray(p.exterior.coords), closed=True, **kw))
            for h in p.interiors:
                ax.add_patch(MPoly(np.asarray(h.coords), closed=True, fc='white', ec='none', zorder=kw.get('zorder', 1)+0.01))
    fill(o['free'], fc='white', ec='none', zorder=1)
    # zonas coloridas (leitura rapida)
    X = o['X']
    zone = lambda g, c: fill(o['free'].intersection(g), fc=c, ec='none', alpha=0.55, zorder=1.5)
    zone(box(3, 2, X-0.15 if o['key'] != 'A' else 6.9, 6.92), '#e9e2f7')
    if o['key'] == 'A': zone(box(6.9, 6.05, 7.85, 7.06), '#e9e2f7')
    zone(box(3, 7.0, 7.9, 10.4).difference(box(o['corr'][0]-0.01, 7.0, 7.9, 8.21)), '#e9e2f7')
    c = o['corr']; zone(box(c[0], c[2], c[1], c[3]), '#fff2cc')
    fill(o['keep'], fc='#3a3a3a', ec='#222', lw=0.5, zorder=5)
    fill(o['new'], fc='#d9412b', ec='#8f1d0f', lw=0.7, hatch='////', zorder=6)
    fill(o['demolished'], fc='none', ec='#f08c00', lw=1.1, ls='--', hatch='xx', zorder=6)

    def rect(x0, y0, x1, y1, ec='#5b4a32', fc='#efe7da', lw=0.8, z=3, r=0.0):
        if r: ax.add_patch(FancyBboxPatch((x0+r, y0+r), x1-x0-2*r, y1-y0-2*r, boxstyle=f'round,pad={r}', fc=fc, ec=ec, lw=lw, zorder=z))
        else: ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc=fc, ec=ec, lw=lw, zorder=z))
    def door(hx, hy, w, start, sweep):
        a = math.radians(start)
        ax.plot([hx, hx+w*math.cos(a)], [hy, hy+w*math.sin(a)], color='#1f5f8b', lw=1.2, zorder=4)
        t1, t2 = sorted([start, start+sweep])
        ax.add_patch(Arc((hx, hy), 2*w, 2*w, theta1=t1, theta2=t2, color='#1f5f8b', lw=0.7, zorder=4))
    def glass(a, b, col):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=col, lw=3.0, solid_capstyle='butt', zorder=7)
    def dim(p, q, t, off=(0, 0), fs=7.5):
        ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle='<->', color='#c2185b', lw=0.8, shrinkA=0, shrinkB=0), zorder=10)
        ax.text((p[0]+q[0])/2+off[0], (p[1]+q[1])/2+off[1], t, color='#c2185b', fontsize=fs, ha='center', va='center', zorder=10,
                bbox=dict(fc='white', ec='none', pad=0.4, alpha=0.85))

    w = X - 0.15
    split = 6.90 if o['key'] == 'A' else w
    glass(d['open']['PJ1']['a'], d['open']['PJ1']['b'], '#0a84ff')
    glass((split+0.15, ya(split+0.15)), J['b'], '#0a84ff')
    glass(J['a'], (split, ya(split)), '#7a5cff')
    glass(d['open']['PJ2']['a'], d['open']['PJ2']['b'], '#7a5cff')

    # ---- SUITE ----
    sw = 6.90 if o['key'] == 'A' else w           # face da parede onde encosta a cabeceira
    rect(sw-1.98, 3.62, sw, 5.20, fc='#f3efe8'); rect(sw-0.22, 3.70, sw, 5.12, fc='#d8cbb5')
    rect(sw-0.45, 3.15, sw, 3.58, fc='#e2d6c2'); rect(sw-0.45, 5.24, sw, 5.67, fc='#e2d6c2')
    if o['key'] == 'A':
        rect(4.45, 6.30, 6.85, 6.90); door(7.80, 7.06, 0.73, 270, -90)
    else:
        rect(4.45, 6.30, w-0.95, 6.90)
        door(o['suite_door'][0], o['suite_door'][1], 0.80, 270, -90)
        door(o['dorm_door'][0], o['dorm_door'][1], 0.80, 90, 90)
    rect(3.55, 2.70, 4.55, 3.12)                  # bancada de estudo junto a fachada
    # ---- DORM ----
    rect(4.20, 8.45, 5.58, 10.33, fc='#f3efe8'); rect(4.20, 10.10, 5.58, 10.33, fc='#d8cbb5')
    rect(3.72, 9.85, 4.17, 10.33, fc='#e2d6c2'); rect(5.61, 9.85, 6.06, 10.33, fc='#e2d6c2')
    wd_end = 6.70 if o['key'] == 'A' else o['corr'][0]-0.17
    rect(3.15, 7.08, wd_end, 7.68)
    if o['key'] == 'A': door(7.80, 8.20, 0.73, 90, 90)

    # ---- LIVING: estar encostado na nova parede ----
    tvx = X if o['key'] != 'A' else 7.05
    ty0, ty1 = (3.85, 5.75) if o['key'] == 'A' else (4.05, 5.95)
    rect(tvx, ty0, tvx+0.30, ty1, fc='#e9dfcf'); ax.plot([tvx+0.05]*2, [ty0+0.35, ty1-0.35], color='k', lw=2.6, zorder=5)
    sofa_f = tvx + 1.60; sofa_b = sofa_f + 0.90
    rect(tvx+0.55, 3.85, sofa_b+0.15, 6.05, fc='#f6f2ea', ec='#b9ab92', lw=0.5, z=2)
    rect(tvx+0.80, 4.45, tvx+1.30, 5.45, fc='#e9dfcf', r=0.04)
    rect(sofa_f, 3.95, sofa_b, 5.95, fc='#efe9df', r=0.06); rect(sofa_b-0.25, 4.10, sofa_b, 5.80, fc='#e2d9c8', lw=0.5)
    # ---- ILHA COMPRIDA E-O (cooktop + banquetas voltadas para a sacada) ----
    ix0, ix1, iy0, iy1 = sofa_b + 0.70, 12.40, 5.05, 6.00
    rect(ix0, iy0, ix1, iy1, fc='#dfe7ec', ec='#34515e', lw=1.0)
    rect(ix0, iy0, ix1, iy0+0.30, fc='#cfdbe2', ec='#34515e', lw=0.4)          # tampo em balanco p/ banquetas
    rect(ix1-1.05, iy0+0.40, ix1-0.45, iy1-0.05, fc='#2d2d2d', ec='#2d2d2d', z=4)   # cooktop
    n_st = int((ix1-ix0-0.2)//0.55)
    for k in range(n_st):
        ax.add_patch(Circle((ix0+0.35+k*0.55, iy0-0.22), 0.17, fc='#ebe4d7', ec='#5b4a32', zorder=3))
    # bancada em L ao fundo: geladeira + torre forno na parede norte, cuba na divisa
    rect(11.60, 6.89, 12.33, 7.49, fc='#c9d6de', ec='#34515e')
    ax.plot([11.60, 12.33], [6.89, 7.49], color='#34515e', lw=0.4, zorder=4); ax.plot([11.60, 12.33], [7.49, 6.89], color='#34515e', lw=0.4, zorder=4)
    rect(12.33, 6.89, 13.28, 7.49, fc='#dfe7ec', ec='#34515e')
    rect(12.68, 6.00, 13.28, 6.89, fc='#dfe7ec', ec='#34515e')
    rect(12.76, 6.10, 13.20, 6.65, fc='#b9c3c9', ec='#34515e', z=4)
    # ---- MESA (posicao da R08) 1,40 x 0,80, 4-6 lugares ----
    tx0, tx1, ty0_, ty1_ = 9.10, 10.50, 6.90, 7.70
    rect(tx0, ty0_, tx1, ty1_, fc='#e9dfcf')
    for cx in (9.45, 10.15):
        rect(cx-0.21, ty1_+0.03, cx+0.21, ty1_+0.43, fc='#ebe4d7', r=0.04)
        rect(cx-0.21, ty0_-0.43, cx+0.21, ty0_-0.03, fc='#ebe4d7', r=0.04)
    door(11.57, 9.06, 0.74, 270, -90)

    # ---- cotas principais ----
    dim((ix0, iy1+0.12), (ix1, iy1+0.12), f'ilha {ix1-ix0:.2f}'.replace('.', ','), off=(0, 0.13))
    dim((ix1, 5.5), (13.28, 5.5), '0,88', off=(0, 0.13), fs=6.5)
    dim((12.0, iy1), (12.0, 6.89), '0,89', off=(0.22, 0), fs=6.5)
    dim((sofa_b, 5.5), (ix0, 5.5), '0,70', off=(0, 0.13), fs=6.5)
    dim((10.9, iy0-0.40), (10.9, 3.25+0.1605*(10.9-8.21)+0.05), f'{iy0-0.40-(3.30+0.1605*(10.9-8.21)):.2f}'.replace('.', ','), off=(0.25, 0), fs=6.5)
    dim((tx0-0.02, 7.3), (8.11, 7.3), f'{tx0-8.11:.2f}'.replace('.', ','), off=(0, 0.13), fs=6.5)
    dim((9.8, ty1_+0.45), (9.8, 8.87), f'{8.87-ty1_-0.45:.2f}'.replace('.', ','), off=(0.22, 0), fs=6.5)
    dim((tvx+0.06, 6.25), (sofa_f+0.45, 6.25), f'TV {sofa_f+0.45-tvx-0.06:.2f}'.replace('.', ','), off=(0, 0.13), fs=6.5)
    ar = o['areas']
    def lab(x, y, t, a, fs=9.5):
        ax.text(x, y, t, ha='center', fontsize=fs, fontweight='bold', zorder=9)
        ax.text(x, y-0.32, f'{a:.2f} m²'.replace('.', ','), ha='center', fontsize=fs-1, zorder=9)
    lab(4.05, 4.75, 'SUÍTE', ar['suite']); lab(4.45, 8.05, 'DORM.', ar['dorm']); lab(9.9, 3.95, 'LIVING + COZINHA', ar['living'], 10.5)
    ax.text((c[0]+c[1])/2, 7.62, 'hall\níntimo', ha='center', va='center', fontsize=6.5, zorder=9)
    ax.set_xlim(2.9, 13.5); ax.set_ylim(2.3, 10.5); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(o['title'], fontsize=12, fontweight='bold', loc='left')
    ax.text(0.0, -0.035, o['note'], transform=ax.transAxes, fontsize=9, va='top', color='#333')

opts = [option(k) for k in 'ABC']
fig = plt.figure(figsize=(24, 19), dpi=110)
gs = fig.add_gridspec(2, 2, hspace=0.18, wspace=0.05)
for i, o in enumerate(opts):
    draw(fig.add_subplot(gs[i // 2, i % 2]), o)
tb = fig.add_subplot(gs[1, 1]); tb.axis('off')
rows = [['', 'R08', 'A', 'B', 'C'],
        ['Living + cozinha (m²)', '24,86'] + [f"{o['areas']['living']:.2f}" for o in opts],
        ['Suíte (m²)', '17,82'] + [f"{o['areas']['suite']:.2f}" for o in opts],
        ['Dormitório (m²)', '14,40'] + [f"{o['areas']['dorm']:.2f}" for o in opts],
        ['Vidro do living, fachada sul (m)', '4,70'] + [f"{o['g_liv']:.2f}" for o in opts],
        ['Vidro da suíte, fachada sul (m)', '2,20'] + [f"{o['g_suite']:.2f}" for o in opts],
        ['Portas dos quartos p/ sala?', 'não', 'não', 'não', 'não'],
        ['Mexe no dormitório?', '—', 'não', 'pouco', 'sim']]
rows = [[c.replace('.', ',') for c in r] for r in rows]
t = tb.table(cellText=rows, loc='upper center', cellLoc='center', colWidths=[0.40, 0.12, 0.12, 0.12, 0.12])
t.auto_set_font_size(False); t.set_fontsize(12); t.scale(1, 2.2)
for (r, cc), ce in t.get_celld().items():
    ce.set_edgecolor('#999')
    if r == 0 or cc == 0: ce.set_text_props(fontweight='bold')
tb.text(0.02, 0.28,
        'COZINHA (igual nas 3 opções)\n'
        '• Ilha comprida leste–oeste com cooktop e banquetas voltadas para a sacada.\n'
        '• Ao fundo, bancada em L: geladeira e torre de forno na parede norte, cuba na parede de divisa.\n'
        '• Mesa 1,40 × 0,80 de volta à posição da R08 (perto do hall), para 4 a 6 lugares.\n'
        '• Corredor da cozinha 0,89; passagem entre a mesa e o hall íntimo ≥ 0,99.\n\n'
        'LEGENDA  ■ cinza parede mantida   ■ vermelho parede nova   ▨ laranja demolida\n'
        '         azul = vidro do living   roxo = vidro dos quartos   lilás = quartos   amarelo = hall íntimo',
        fontsize=11.5, va='top', family='DejaVu Sans')
fig.suptitle('Ondinas T6 — Apto 301 a 701 — estudo de layout: 3 posições da parede dos quartos + ilha comprida   '
             '(base R08 · perímetro, fachada, pilares e áreas molhadas mantidos · ESTUDO, não é projeto aprovado)',
             fontsize=14, fontweight='bold', x=0.02, ha='left', y=0.995)
plt.savefig('/home/user/claude/ondinas_T6/06_estudo_opcoes_ABC_ilha.png', bbox_inches='tight', pad_inches=0.2)
for o in opts: print(o['key'], {k: round(v, 2) for k, v in o['areas'].items()}, round(o['g_liv'], 2), round(o['g_suite'], 2))
