"""Layout v4 - Apto 301 a 701 (Ondinas T6), base R08. Perimetro inalterado; so particoes internas e layout.
Conceito: hall intimo da R08 mantido (3 portas + lavanderia no antigo 'braco' do dormitorio), suite com vestibulo,
parede suite|living recuada ate x 6,50 so na faixa da fachada, cozinha em U aberta com bancada tradicional N-S."""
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
fridge_wall = box(10.55, 7.49, 11.57, 7.69)          # ja removida no modelo (pedido anterior)

demol = unary_union([box(7.80, 3.31, 8.22, 5.90),     # metade sul da parede suite|living (pilar de fachada mantido)
                     box(6.70, 7.25, 7.00, 8.05)])    # vao da nova porta do dormitorio (no hall)
new = unary_union([box(6.50, 2.95, 6.65, 6.05),       # nova parede suite|living (cabeceira da cama / parede da TV)
                   box(6.50, 5.90, 7.95, 6.05),       # fecha o vestibulo da suite
                   box(6.77, 8.25, 6.92, 10.36)])     # dormitorio retangular | lavanderia
W_keep = W_old.difference(demol)
W = unary_union([W_keep, new])
demolished = unary_union([W_old.intersection(demol), fridge_wall])

unit = Polygon([(3.03,2.47),(5.70,2.89),(7.86,3.26),(8.21,3.30),(12.82,4.04),(13.30,4.10),(13.30,7.70),(11.8,7.70),
                (11.8,8.9),(8.15,8.9),(8.15,8.07),(7.85,8.07),(7.85,10.34),(3.05,10.34),(3.05,7.06),(4.40,7.06),(4.40,5.40),(3.03,5.40)])
free_old = unit.difference(W_old); free = unit.difference(W)
A = lambda f, b: f.intersection(b).area
ref_old = {'suite': A(free_old, box(3,2,7.9,6.92)), 'dorm': A(free_old, box(3,7.0,7.9,10.4)) - A(free_old, box(6.94,7.07,7.85,8.2)),
           'living': A(free_old, box(7.9,2,13.3,9.1))}
plan_ref = {'suite': 17.82, 'dorm': 14.40, 'living': 24.86}
k = {kk: plan_ref[kk]/ref_old[kk] for kk in plan_ref}
areas = {'suite': (A(free, box(3,2,6.5,6.92)) + A(free, box(6.5,6.05,7.84,7.06)))*k['suite'],
         'dorm': A(free, box(3,7.0,6.77,10.4))*k['dorm'],
         'living': (A(free, box(6.65,2,13.3,5.9)) + A(free, box(7.95,5.9,13.3,9.1)))*k['living'],
         'hall': A(free, box(6.92,7.07,7.84,8.2)), 'lav': A(free, box(6.92,8.2,7.84,10.4))}
print({kk: round(v, 2) for kk, v in areas.items()})

fig, ax = plt.subplots(figsize=(17, 12.2), dpi=150)
img = np.asarray(Image.open('plan_1cm.png').convert('L'))
ax.imshow(img, cmap='gray', extent=[0, img.shape[1]/100, 0, img.shape[0]/100], alpha=0.28, zorder=0, vmin=0, vmax=255)

def fill(g, **kw):
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.area < 1e-5: continue
        ax.add_patch(MPoly(np.asarray(p.exterior.coords), closed=True, **kw))
        for h in p.interiors:
            ax.add_patch(MPoly(np.asarray(h.coords), closed=True, fc='white', ec='none', zorder=kw.get('zorder', 1)+0.01))
fill(free, fc='white', ec='none', zorder=1)
zone = lambda g, c: fill(free.intersection(g), fc=c, ec='none', alpha=0.6, zorder=1.5)
zone(unary_union([box(3,2,6.5,6.92), box(6.5,6.05,7.84,7.06), box(3,7.0,6.77,10.4)]), '#ece6f7')   # quartos
zone(box(6.92,7.07,7.84,8.2), '#fff2cc')                                                           # hall intimo
zone(box(6.92,8.2,7.84,10.4), '#dff1ec')                                                           # lavanderia
zone(box(11.78,4.9,13.3,7.49), '#e7eef3')                                                          # cozinha
fill(W_keep, fc='#3a3a3a', ec='#222', lw=0.5, zorder=5)
fill(new, fc='#d9412b', ec='#8f1d0f', lw=0.8, hatch='////', zorder=6)
fill(demolished, fc='none', ec='#f08c00', lw=1.3, ls='--', hatch='xx', zorder=6)

def rect(x0, y0, x1, y1, ec='#5b4a32', fc='#efe7da', lw=0.9, z=3, r=0.0):
    if r: ax.add_patch(FancyBboxPatch((x0+r, y0+r), x1-x0-2*r, y1-y0-2*r, boxstyle=f'round,pad={r}', fc=fc, ec=ec, lw=lw, zorder=z))
    else: ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc=fc, ec=ec, lw=lw, zorder=z))
def door(hx, hy, w, start, sweep):
    a = math.radians(start)
    ax.plot([hx, hx+w*math.cos(a)], [hy, hy+w*math.sin(a)], color='#1f5f8b', lw=1.6, zorder=4)
    t1, t2 = sorted([start, start+sweep])
    ax.add_patch(Arc((hx, hy), 2*w, 2*w, theta1=t1, theta2=t2, color='#1f5f8b', lw=0.8, zorder=4))
def glass(a, b, c):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=3.4, solid_capstyle='butt', zorder=7)
def tag(x, y, t, fs=7.5, c='#4a3b28', rot=0):
    ax.text(x, y, t, ha='center', va='center', fontsize=fs, color=c, zorder=8, rotation=rot)
def dim(p, q, t, off=(0, 0), fs=8):
    ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle='<->', color='#c2185b', lw=0.9, shrinkA=0, shrinkB=0), zorder=10)
    ax.text((p[0]+q[0])/2+off[0], (p[1]+q[1])/2+off[1], t, color='#c2185b', fontsize=fs, ha='center', va='center', zorder=10,
            bbox=dict(fc='white', ec='none', pad=0.5, alpha=0.9))

J = d['open']['J02']; ya = lambda x: J['a'][1] + (J['b'][1]-J['a'][1])*(x-J['a'][0])/(J['b'][0]-J['a'][0])
Lj = math.hypot(J['b'][0]-J['a'][0], J['b'][1]-J['a'][1]); dxj = J['b'][0]-J['a'][0]
glass(d['open']['PJ1']['a'], d['open']['PJ1']['b'], '#0a84ff')
glass((6.65, ya(6.65)), J['b'], '#0a84ff')
glass(J['a'], (6.50, ya(6.50)), '#7a5cff')
glass(d['open']['PJ2']['a'], d['open']['PJ2']['b'], '#7a5cff')
g_suite = Lj*(6.50-J['a'][0])/dxj; g_liv = 4.70 + Lj*(J['b'][0]-6.65)/dxj

# ================= SUITE =================
rect(4.52, 3.58, 6.50, 5.16, fc='#f3efe8'); rect(6.28, 3.66, 6.50, 5.08, fc='#d8cbb5')        # cama queen + cabeceira
rect(4.62, 3.66, 5.10, 5.08, fc='#ebe4d7', lw=0.5)                                             # peseira
rect(6.05, 3.12, 6.50, 3.55, fc='#e2d6c2'); rect(6.05, 5.19, 6.50, 5.62, fc='#e2d6c2')        # criados
rect(4.45, 6.30, 6.45, 6.90)                                                                     # armario 2,00
for xx in (4.95, 5.45, 5.95): ax.plot([xx, xx], [6.30, 6.90], color='#5b4a32', lw=0.5, zorder=4)
tag(5.45, 6.60, 'armário 2,00')
rect(3.45, 2.70, 4.65, 3.12); tag(4.05, 2.91, 'bancada estudo', 6.5)
door(7.80, 7.06, 0.73, 270, -90)                                                                 # porta da suite (no hall)
tag(7.30, 6.80, 'vestíbulo', 7)
# ================= DORMITORIO (retangular) =================
rect(4.20, 8.45, 5.58, 10.33, fc='#f3efe8'); rect(4.20, 10.10, 5.58, 10.33, fc='#d8cbb5')     # cama casal
rect(3.72, 9.85, 4.17, 10.33, fc='#e2d6c2'); rect(5.61, 9.85, 6.06, 10.33, fc='#e2d6c2')
rect(3.15, 7.08, 5.90, 7.68)                                                                     # armario 2,75
for xx in (3.84, 4.53, 5.22): ax.plot([xx, xx], [7.08, 7.68], color='#5b4a32', lw=0.5, zorder=4)
tag(4.52, 7.38, 'armário 2,75')
rect(6.22, 8.55, 6.77, 9.85); tag(6.50, 9.20, 'escrivaninha', 6.5, rot=90)
rect(5.85, 8.95, 6.20, 9.45, r=0.04)
door(6.77, 8.05, 0.80, 180, 90)                                                                  # porta do dormitorio (no hall)
# ================= LAVANDERIA (antigo "braco" do dormitorio, junto a hidraulica do BWC social) =================
rect(7.20, 9.70, 7.84, 10.33, fc='#dfe7ec', ec='#34515e'); ax.add_patch(Circle((7.52, 10.01), 0.22, fc='none', ec='#34515e', zorder=4))
tag(7.52, 9.55, 'lava-seca', 6.5)
rect(7.30, 8.95, 7.84, 9.50, fc='#dfe7ec', ec='#34515e'); rect(7.38, 9.03, 7.76, 9.42, fc='#b9c3c9', ec='#34515e', z=4)
tag(7.15, 9.22, 'tanque', 6.5, rot=90)
rect(6.94, 9.70, 7.18, 10.33, fc='#efe7da'); tag(7.06, 10.0, 'rouparia', 5.5, rot=90)
for xx in (6.95, 7.38):                                                                          # porta de correr 2 folhas
    ax.plot([xx, xx+0.46], [8.22 + (0.03 if xx > 7 else 0)]*2, color='#1f5f8b', lw=2.2, zorder=6)
# ================= LIVING =================
rect(6.65, 3.85, 6.95, 5.85, fc='#e9dfcf'); ax.plot([6.70, 6.70], [4.25, 5.45], color='k', lw=3.0, zorder=5)
tag(6.80, 3.70, 'TV', 7)
rect(7.25, 3.65, 9.40, 6.05, fc='#f6f2ea', ec='#b9ab92', lw=0.6, z=2)                         # tapete
rect(7.45, 4.35, 7.95, 5.35, fc='#e9dfcf', r=0.04)                                              # mesa de centro
rect(8.25, 3.85, 9.15, 5.85, fc='#efe9df', r=0.06); rect(8.90, 4.00, 9.15, 5.70, fc='#e2d9c8', lw=0.5)
tag(8.62, 4.85, 'sofá 2,00', 7.5, rot=90)
# mesa de jantar 1,20 x 0,80 (posicao da R08)
rect(8.95, 6.80, 10.15, 7.60, fc='#e9dfcf')
for cx in (9.25, 9.85):
    rect(cx-0.21, 7.63, cx+0.21, 8.03, fc='#ebe4d7', r=0.04); rect(cx-0.21, 6.37, cx+0.21, 6.77, fc='#ebe4d7', r=0.04)
tag(9.55, 7.20, 'jantar 4 lug.', 7)
# ================= COZINHA EM U ABERTA =================
rect(11.13, 4.85, 11.78, 6.60, fc='#dfe7ec', ec='#34515e', lw=1.1)                             # bancada tradicional h 0,90
rect(10.83, 4.85, 11.13, 6.60, fc='#cfdbe2', ec='#34515e', lw=0.5)                             # balcao/tampo em balanco
tag(11.46, 5.72, 'BANCADA\n1,75 × 0,95', 7.5, c='#203a45', rot=90)
for yy in (5.15, 5.72, 6.29): ax.add_patch(Circle((10.62, yy), 0.17, fc='#ebe4d7', ec='#5b4a32', zorder=3))
rect(11.85, 6.85, 12.60, 7.49, fc='#c9d6de', ec='#34515e')                                     # geladeira
ax.plot([11.85, 12.60], [6.85, 7.49], color='#34515e', lw=0.5, zorder=4); ax.plot([11.85, 12.60], [7.49, 6.85], color='#34515e', lw=0.5, zorder=4)
tag(12.22, 7.17, 'geladeira', 6.5, c='#203a45')
rect(12.60, 6.85, 13.28, 7.49, fc='#d3dde3', ec='#34515e'); tag(12.94, 7.17, 'torre\nforno', 6, c='#203a45')
rect(12.68, 5.06, 13.28, 6.85, fc='#dfe7ec', ec='#34515e')
rect(12.75, 5.20, 13.20, 5.80, fc='#2d2d2d', ec='#2d2d2d', z=4); tag(12.50, 5.50, 'cooktop', 6.5, c='#203a45', rot=90)
rect(12.78, 6.05, 13.18, 6.65, fc='#b9c3c9', ec='#34515e', z=4); tag(12.50, 6.35, 'cuba', 6.5, c='#203a45', rot=90)
door(11.57, 9.06, 0.74, 270, -90); tag(11.20, 8.55, 'entrada', 7.5)

# ================= rotulos =================
def label(x, y, t, a, sz=13):
    ax.text(x, y, t, ha='center', va='center', fontsize=sz, fontweight='bold', color='#1d1d1d', zorder=9)
    ax.text(x, y-0.30, f'{a:.2f} m²'.replace('.', ','), ha='center', va='center', fontsize=sz-2, color='#1d1d1d', zorder=9)
label(3.95, 4.70, 'SUÍTE', areas['suite'])
label(4.55, 8.25, 'DORMITÓRIO', areas['dorm'])
label(10.15, 4.40, 'LIVING / JANTAR / COZINHA', areas['living'], 13)
ax.text(7.38, 7.62, 'hall\níntimo', ha='center', va='center', fontsize=7.5, zorder=9)
ax.text(7.38, 8.65, 'LAVAND.', ha='center', va='center', fontsize=7.5, fontweight='bold', zorder=9)

# ================= cotas de uso =================
dim((6.95, 6.20), (8.70, 6.20), 'TV → sofá 1,75–2,10', off=(0, 0.13), fs=7)
dim((6.95, 4.85), (7.45, 4.85), '0,50', off=(0, 0.13), fs=7)
dim((7.95, 4.85), (8.25, 4.85), '0,30', off=(0, -0.13), fs=7)
dim((9.15, 5.00), (10.45, 5.00), 'passagem 1,30', off=(0, 0.13))
dim((11.78, 5.95), (12.68, 5.95), '0,90', off=(0, 0.13))
dim((11.45, 6.60), (11.45, 7.49), '0,89', off=(0.22, 0), fs=7)
dim((11.45, 4.85), (11.45, 3.80), '1,05', off=(0.22, 0), fs=7)
dim((9.55, 8.03), (9.55, 8.87), '0,84', off=(0.22, 0), fs=7)
dim((8.11, 7.30), (8.95, 7.30), '0,84', off=(0, 0.13), fs=7)
dim((10.15, 7.20), (10.83, 7.20), '0,68', off=(0, 0.13), fs=7)
dim((8.70, 5.85), (8.70, 6.37), '0,52', off=(0.22, 0), fs=7)
dim((3.13, 4.10), (4.52, 4.10), '1,39', off=(0, 0.13), fs=7.5)
dim((5.30, 5.16), (5.30, 6.30), '1,14', off=(0.22, 0), fs=7.5)
dim((4.90, 7.68), (4.90, 8.45), '0,77', off=(0.22, 0), fs=7.5)
dim((6.92, 7.85), (7.83, 7.85), '0,91', off=(0, 0.12), fs=6.5)

ax.set_xlim(1.2, 14.4); ax.set_ylim(1.4, 10.9); ax.set_aspect('equal'); ax.axis('off')
fig.text(0.02, 0.985, 'PLANTA PROPOSTA v4 — Apto 301 a 701 (3º ao 7º pav.) — Ondinas T6   |   base: Anteprojeto R08 (18/12/2026)',
         fontsize=13, fontweight='bold', va='top')
fig.text(0.02, 0.962, 'ESTUDO, não é projeto aprovado.  PERÍMETRO INALTERADO: fachada, esquadrias externas, pilares, shafts, '
         'divisas, porta de entrada e banheiros nas posições da R08. Só partições internas e layout.', fontsize=10, va='top')
leg = [Patch(fc='#3a3a3a', label='parede mantida (R08)'), Patch(fc='#d9412b', hatch='////', label='parede nova'),
       Patch(fc='none', ec='#f08c00', ls='--', hatch='xx', label='parede removida'),
       Line2D([0], [0], color='#0a84ff', lw=3, label='vidro do living'), Line2D([0], [0], color='#7a5cff', lw=3, label='vidro dos quartos'),
       Line2D([0], [0], color='#c2185b', lw=1, label='distância livre (m)')]
ax.legend(handles=leg, loc='lower left', fontsize=9, frameon=True)
tab = [('', 'R08', 'v4', 'Δ'),
       ('Living + jantar + cozinha (m²)', '24,86', f"{areas['living']:.2f}", f"+{areas['living']-24.86:.2f}"),
       ('Suíte (m²)', '17,82', f"{areas['suite']:.2f}", f"{areas['suite']-17.82:.2f}"),
       ('Dormitório (m²)', '14,40', f"{areas['dorm']:.2f}", f"{areas['dorm']-14.40:.2f}"),
       ('Lavanderia (m²)', '—', f"{areas['lav']:.2f}", 'nova'),
       ('Vidro do living, fachada sul (m)', '4,70', f"{g_liv:.2f}", f"+{g_liv-4.70:.2f}"),
       ('Vidro da suíte, fachada sul (m)', '2,20', f"{g_suite:.2f}", f"{g_suite-2.20:.2f}")]
tb = fig.add_axes([0.70, 0.07, 0.29, 0.19]); tb.axis('off')
t = tb.table(cellText=[[c.replace('.', ',') for c in r] for r in tab], loc='center', cellLoc='center', colWidths=[0.48, 0.15, 0.17, 0.17])
t.auto_set_font_size(False); t.set_fontsize(9); t.scale(1, 1.35)
for (r, c), ce in t.get_celld().items():
    ce.set_edgecolor('#999')
    if r == 0: ce.set_text_props(fontweight='bold')
plt.savefig('/home/user/claude/ondinas_T6/07_planta_proposta_v4.png', bbox_inches='tight', pad_inches=0.15)
print(round(g_liv, 2), round(g_suite, 2))
