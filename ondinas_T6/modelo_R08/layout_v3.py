"""Proposta de layout v2 - Apto 301 a 701 (Ondinas T6), base R08.
Perimetro, fachada, pilares, shafts e areas molhadas inalterados; so particoes internas e layout."""
import json, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle, Arc, Circle, FancyBboxPatch
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
from PIL import Image

d = json.load(open('scene.json'))
W_old = unary_union([Polygon(w['ext']) for w in d['walls']])

# ---------------- alteracoes de particoes ----------------
demol = [
    box(7.80, 3.31, 8.22, 7.12),   # particao suite/living (w7), mantem pilar de fachada
    box(6.70, 7.08, 7.10, 8.30),   # canto do dormitorio / corredor atual
    box(6.05, 6.84, 6.85, 7.10),   # vao da nova porta da suite
]
fridge_wall = box(10.55, 7.49, 11.57, 7.69)   # ja removida (parede atras da antiga geladeira)
P1 = box(6.90, 3.00, 7.05, 7.07)            # nova particao suite | living (alinhada ao corredor)
P2 = box(5.85, 7.06, 6.00, 8.35)            # parede oeste do novo corredor
P3a = box(5.85, 8.20, 6.05, 8.35)           # parede norte do corredor (porta do dormitorio 6.05-6.85)
P3b = box(6.85, 8.20, 7.85, 8.35)           # fecha a antiga porta do dormitorio
new_walls = unary_union([P1, P2, P3a, P3b])
demol_u = unary_union(demol)
W_keep = W_old.difference(demol_u)
W_new = unary_union([W_keep, new_walls])
demolished = unary_union([W_old.intersection(demol_u), fridge_wall])

unit = Polygon([(3.03,2.47),(5.70,2.89),(7.86,3.26),(8.21,3.30),(12.82,4.04),(13.30,4.10),(13.30,7.70),(11.8,7.70),
                (11.8,8.9),(8.15,8.9),(8.15,8.07),(7.85,8.07),(7.85,10.34),(3.05,10.34),(3.05,7.06),(4.40,7.06),(4.40,5.40),(3.03,5.40)])
free_old = unit.difference(W_old); free_new = unit.difference(W_new)
A = lambda f, b: f.intersection(b).area
areas_old = {'suite': A(free_old, box(3,2,7.9,6.92)), 'dorm': A(free_old, box(3,7.0,7.9,10.4)) - A(free_old, box(6.94,7.07,7.85,8.2)),
             'living': A(free_old, box(7.9,2,13.3,9.1)) + A(free_old, box(6.94,7.07,7.85,8.2))}
areas_new = {'suite': A(free_new, box(3,2,6.9,6.92)),
             'dorm': A(free_new, box(3,7.0,5.86,8.36)) + A(free_new, box(3,8.34,7.9,10.4)),
             'corr': A(free_new, box(6.0,7.07,6.9,8.2)),
             'living': A(free_new, box(6.95,2,13.3,9.1))}
plan_ref = {'suite': 17.82, 'dorm': 14.40, 'living': 24.86}
# corrige pelo fator planta/medido (metodo confere com a R08 em ~1-2%)
areas = {k: areas_new[k]*plan_ref[k]/areas_old[k] for k in plan_ref}
areas['corr'] = areas_new['corr']
print({k: round(v,2) for k,v in areas.items()}, {k: round(v,2) for k,v in areas_old.items()})

# ---------------- desenho ----------------
fig, ax = plt.subplots(figsize=(16.5, 11.7), dpi=150)
img = Image.open('plan_1cm.png').convert('L')
ax.imshow(np.asarray(img), cmap='gray', extent=[0, img.size[0]/100, 0, img.size[1]/100], alpha=0.33, zorder=0, vmin=0, vmax=255)

def fill(g, **kw):
    gs = g.geoms if hasattr(g, 'geoms') else [g]
    for p in gs:
        if p.area < 1e-5: continue
        ax.add_patch(MPoly(np.asarray(p.exterior.coords), closed=True, **kw))
        for h in p.interiors:
            ax.add_patch(MPoly(np.asarray(h.coords), closed=True, fc='white', ec='none', zorder=kw.get('zorder', 1)+0.01))

fill(free_new, fc='white', ec='none', zorder=1)                       # apaga layout antigo
fill(W_keep, fc='#3a3a3a', ec='#222', lw=0.6, zorder=5)
fill(new_walls, fc='#d9412b', ec='#8f1d0f', lw=0.8, hatch='////', zorder=6)
fill(demolished, fc='none', ec='#f08c00', lw=1.4, ls='--', hatch='xx', zorder=6)

def rect(x0, y0, x1, y1, ec='#1f5f8b', fc='#e8f1f8', lw=1.0, z=3, r=0.0):
    if r:
        ax.add_patch(FancyBboxPatch((x0+r, y0+r), x1-x0-2*r, y1-y0-2*r, boxstyle=f'round,pad={r}', fc=fc, ec=ec, lw=lw, zorder=z))
    else:
        ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc=fc, ec=ec, lw=lw, zorder=z))

def door(hx, hy, w, start, sweep, z=4):
    """porta de giro: dobradica (hx,hy), largura w, folha aberta no angulo start (graus), arco de sweep"""
    a = math.radians(start)
    ax.plot([hx, hx+w*math.cos(a)], [hy, hy+w*math.sin(a)], color='#1f5f8b', lw=1.6, zorder=z)
    t1, t2 = sorted([start, start+sweep])
    ax.add_patch(Arc((hx, hy), 2*w, 2*w, theta1=t1, theta2=t2, color='#1f5f8b', lw=0.8, ls='-', zorder=z))

def glass(a, b, c='#0a84ff', lw=3.2, z=7):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=lw, solid_capstyle='butt', zorder=z)

# esquadrias
J = d['open']['J02']; ya = lambda x: J['a'][1] + (J['b'][1]-J['a'][1])*(x-J['a'][0])/(J['b'][0]-J['a'][0])
glass(d['open']['PJ1']['a'], d['open']['PJ1']['b'])
glass((7.05, ya(7.05)), J['b'])                    # trecho do antigo J02 que passa ao living
glass(J['a'], (6.90, ya(6.90)), c='#7a5cff')       # porta-janela da suite (reduzida)
glass(d['open']['PJ2']['a'], d['open']['PJ2']['b'], c='#7a5cff')

# ---------- SUITE ----------
rect(4.92, 3.62, 6.90, 5.20, fc='#f3efe8', ec='#5b4a32')               # cama queen 1,58x1,98 (cabeceira na nova particao)
rect(6.68, 3.70, 6.90, 5.12, fc='#d8cbb5', ec='#5b4a32')               # cabeceira
rect(5.05, 3.70, 5.55, 5.12, fc='#ebe4d7', ec='#5b4a32', lw=0.6)        # peseira
rect(6.45, 3.15, 6.90, 3.58, fc='#e2d6c2', ec='#5b4a32')               # criado sul
rect(6.45, 5.24, 6.90, 5.67, fc='#e2d6c2', ec='#5b4a32')               # criado norte
rect(4.45, 6.30, 5.95, 6.90, fc='#efe7da', ec='#5b4a32')               # armario 1,50 x 0,60
for xx in (4.95, 5.45): ax.plot([xx, xx], [6.30, 6.90], color='#5b4a32', lw=0.5, zorder=4)
rect(3.55, 2.62+0.07, 4.65, 3.12, fc='#efe7da', ec='#5b4a32')          # bancada/escrivaninha junto a fachada
door(6.85, 6.90, 0.80, 270, -90)                                       # porta da suite (abre para dentro)

# ---------- CORREDOR / DORMITORIO ----------
door(6.85, 8.35, 0.80, 90, 90)                                         # porta do dormitorio
rect(4.20, 8.45, 5.58, 10.33, fc='#f3efe8', ec='#5b4a32')               # cama casal 1,38 x 1,88
rect(4.20, 10.10, 5.58, 10.33, fc='#d8cbb5', ec='#5b4a32')
rect(3.72, 9.85, 4.17, 10.33, fc='#e2d6c2', ec='#5b4a32'); rect(5.61, 9.85, 6.06, 10.33, fc='#e2d6c2', ec='#5b4a32')
rect(3.15, 7.08, 5.83, 7.68, fc='#efe7da', ec='#5b4a32')               # armario 2,68 x 0,60
for xx in (3.82, 4.49, 5.16): ax.plot([xx, xx], [7.08, 7.68], color='#5b4a32', lw=0.5, zorder=4)
rect(6.35, 9.80, 7.80, 10.33, fc='#efe7da', ec='#5b4a32')              # escrivaninha
rect(6.85, 9.30, 7.30, 9.75, fc='#ebe4d7', ec='#5b4a32', r=0.05)       # cadeira

# ---------- LIVING ----------
rect(7.05, 4.15, 7.35, 6.25, fc='#e9dfcf', ec='#5b4a32')               # rack/painel TV 0,30
ax.plot([7.10, 7.10], [4.55, 5.85], color='black', lw=3.0, zorder=5)    # TV 65"
rect(7.65, 3.95, 9.80, 6.45, fc='#f6f2ea', ec='#b9ab92', lw=0.6, z=2)  # tapete
rect(7.85, 4.70, 8.35, 5.70, fc='#e9dfcf', ec='#5b4a32', r=0.04)       # mesa de centro
rect(8.65, 4.10, 9.55, 6.30, fc='#efe9df', ec='#5b4a32', r=0.06)       # sofa 2,20 x 0,90
rect(9.30, 4.25, 9.55, 6.15, fc='#e2d9c8', ec='#5b4a32', lw=0.6)       # encosto
ax.add_patch(Circle((7.62, 3.80), 0.36, fc='#efe9df', ec='#5b4a32', zorder=3))   # poltrona leitura junto ao novo vidro
# BANCADA (ilha) 1,40 x 0,65 paralela a cozinha + MESA 1,00 x 0,90 acoplada a oeste (h 0,75), 4 lugares
rect(11.13, 5.35, 11.78, 6.75, fc='#dfe7ec', ec='#34515e')             # bancada h 0,90 (preparo / apoio)
rect(10.13, 5.60, 11.13, 6.50, fc='#e9dfcf', ec='#5b4a32')             # mesa acoplada
for cx in (10.40, 10.86):
    rect(cx-0.21, 6.53, cx+0.21, 6.93, fc='#ebe4d7', ec='#5b4a32', r=0.04)
    rect(cx-0.21, 5.17, cx+0.21, 5.57, fc='#ebe4d7', ec='#5b4a32', r=0.04)
ax.add_patch(Circle((11.45, 5.10), 0.17, fc='#ebe4d7', ec='#5b4a32', zorder=3))  # banqueta na ponta da bancada
# cozinha linear na divisa: cooktop+forno, cuba, coluna geladeira na ponta norte
rect(12.68, 5.06, 13.28, 6.74, fc='#dfe7ec', ec='#34515e')
rect(12.68, 6.76, 13.28, 7.49, fc='#c9d6de', ec='#34515e')             # geladeira 0,73
ax.plot([12.68, 13.28], [6.76, 7.49], color='#34515e', lw=0.5, zorder=4); ax.plot([12.68, 13.28], [7.49, 6.76], color='#34515e', lw=0.5, zorder=4)
rect(12.75, 5.25, 13.20, 5.85, fc='#2d2d2d', ec='#2d2d2d', z=4)       # cooktop (forno embaixo)
rect(12.78, 6.05, 13.18, 6.60, fc='#b9c3c9', ec='#34515e', z=4)       # cuba
# porta de entrada (abre para dentro)
door(11.57, 9.06, 0.74, 270, -90)

# ---------- textos ----------
def label(x, y, t, a, sz=13):
    ax.text(x, y, t, ha='center', va='center', fontsize=sz, fontweight='bold', color='#1d1d1d', zorder=9)
    ax.text(x, y-0.30, f'A: {a:.2f} m²'.replace('.', ','), ha='center', va='center', fontsize=sz-2, color='#1d1d1d', zorder=9)
label(4.02, 4.95, 'SUÍTE', areas['suite'])
label(4.40, 8.22, 'DORMITÓRIO', areas['dorm'])
label(10.70, 4.60, 'LIVING / COZINHA', areas['living'], 14)
ax.text(6.45, 7.62, 'hall\níntimo\n0,85', ha='center', va='center', fontsize=7.5, color='#333', zorder=9)

def dim(p, q, t, off=(0, 0), c='#c2185b', fs=8):
    ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle='<->', color=c, lw=0.9, shrinkA=0, shrinkB=0), zorder=10)
    mx, my = (p[0]+q[0])/2+off[0], (p[1]+q[1])/2+off[1]
    ax.text(mx, my, t, color=c, fontsize=fs, ha='center', va='center', zorder=10,
            bbox=dict(fc='white', ec='none', pad=0.6, alpha=0.85))
# living
dim((7.35, 5.2), (7.85, 5.2), '0,50', off=(0, 0.13))
dim((8.35, 5.2), (8.65, 5.2), '0,30', off=(0, -0.13))
dim((7.12, 6.62), (9.10, 6.62), 'TV → sofá 2,00', off=(0, 0.12))
dim((9.55, 6.05), (10.13, 6.05), '0,58', off=(0, 0.12))
dim((11.78, 6.05), (12.68, 6.05), 'cozinha 0,90', off=(0, 0.12))
dim((9.10, 4.10), (9.10, 3.39), '0,71', off=(0.22, 0))
dim((8.60, 7.08), (8.60, 8.07), 'circ. 1,00', off=(0.36, 0))
dim((11.30, 6.75), (11.30, 8.88), 'entrada 2,13', off=(0.45, 0))
dim((12.20, 3.86), (12.20, 5.06), 'acesso\nsacada\n1,20', off=(0.0, 0.0))
dim((11.95, 6.75), (11.95, 7.49), '0,74', off=(0.2, 0), fs=7)
# corredor e suite
dim((6.0, 7.30), (6.9, 7.30), '0,90', off=(0, -0.12), fs=7)
dim((7.0, 7.07), (7.0, 8.20), 'vão 1,13', off=(0.34, 0), fs=7)
dim((3.13, 3.85), (4.92, 3.85), '1,79', off=(0, 0.13))
dim((5.70, 5.20), (5.70, 6.30), '1,10', off=(0.2, 0))
dim((5.95, 3.60), (5.95, 2.98), '0,62', off=(0.22, 0))
dim((5.35, 7.68), (5.35, 8.45), '0,77', off=(0.22, 0))

ax.set_xlim(1.2, 14.4); ax.set_ylim(1.3, 10.9); ax.set_aspect('equal'); ax.axis('off')

# legenda / quadro
tx = ('PROPOSTA DE LAYOUT v3 (bancada + mesa acoplada) — Apto 301 a 701 (3º ao 7º pav.) — Ondinas T6  |  base: Anteprojeto R08 (18/12/2026)\n'
      'ESTUDO — não é projeto aprovado. Perímetro, fachada, pilares, shafts e áreas molhadas mantidos; só partições internas e layout.')
fig.text(0.02, 0.975, tx, fontsize=11, va='top', fontweight='bold')
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
leg = [Patch(fc='#3a3a3a', label='parede mantida'), Patch(fc='#d9412b', hatch='////', label='parede nova'),
       Patch(fc='none', ec='#f08c00', ls='--', hatch='xx', label='parede demolida'),
       Line2D([0], [0], color='#0a84ff', lw=3, label='vidro do living'), Line2D([0], [0], color='#7a5cff', lw=3, label='vidro dos quartos'),
       Line2D([0], [0], color='#c2185b', lw=1, label='circulação / distância (m)')]
ax.legend(handles=leg, loc='lower left', fontsize=9, frameon=True, bbox_to_anchor=(0.0, 0.0))

Lj = math.hypot(J['b'][0]-J['a'][0], J['b'][1]-J['a'][1]); dx = J['b'][0]-J['a'][0]
g_suite = Lj*(6.90-J['a'][0])/dx; g_liv_extra = Lj*(J['b'][0]-7.05)/dx
tab = [('', 'R08', 'proposta', 'Δ'),
       ('Living + cozinha (m²)', '24,86', f"{areas['living']:.2f}", f"+{areas['living']-24.86:.2f}"),
       ('Suíte (m²)', '17,82', f"{areas['suite']:.2f}", f"{areas['suite']-17.82:.2f}"),
       ('Dormitório (m²)', '14,40', f"{areas['dorm']:.2f}", f"{areas['dorm']-14.40:.2f}"),
       ('Vidro living – fachada sul (m)', '4,70', f"{4.70+g_liv_extra:.2f}", f"+{g_liv_extra:.2f}"),
       ('Vidro suíte – fachada sul (m)', '2,20', f"{g_suite:.2f}", f"{g_suite-2.20:.2f}")]
cell = [[c.replace('.', ',') for c in r] for r in tab]
tb = fig.add_axes([0.70, 0.06, 0.28, 0.17]); tb.axis('off')
t = tb.table(cellText=cell, loc='center', cellLoc='center', colWidths=[0.46, 0.16, 0.2, 0.18])
t.auto_set_font_size(False); t.set_fontsize(9); t.scale(1, 1.35)
for (r, c), ce in t.get_celld().items():
    if r == 0: ce.set_text_props(fontweight='bold')
    ce.set_edgecolor('#999')
plt.savefig('/home/user/claude/ondinas_T6/05_planta_layout_v3_bancada.png', bbox_inches='tight', pad_inches=0.15)
print('ok', round(g_suite,2), round(g_liv_extra,2))
