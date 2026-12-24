import bpy, bmesh, json, math, sys, os
from mathutils import Vector, geometry

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CAM = ARGS[0] if ARGS else 'living'
RES = int(ARGS[1]) if len(ARGS) > 1 else 800
SAMPLES = int(ARGS[2]) if len(ARGS) > 2 else 64
OUT = ARGS[3] if len(ARGS) > 3 else f'/tmp/{CAM}.png'
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.'
D = json.load(open(os.path.join('/tmp/claude-0/s/062798004879/scratchpad/src', 'scene.json')))

bpy.ops.wm.read_factory_settings(use_empty=True)
DENOISE = bpy.app.build_options.__dict__.get('openimagedenoise', True) if False else ('--nodenoise' not in sys.argv)
sc = bpy.context.scene

PD = 2.60  # pe-direito (forro) - premissa

# ---------------- materials ----------------
def mat(name, color, rough=0.5, metal=0.0, spec=0.5, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m

def tex_floor():
    m = bpy.data.materials.new('porcelanato_amadeirado'); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(9.2)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.37; br.offset_frequency = 1
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 1.20
    br.inputs['Row Height'].default_value = 0.20
    br.inputs['Mortar Size'].default_value = 0.0025
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Color1'].default_value = (0.40, 0.27, 0.16, 1)
    br.inputs['Color2'].default_value = (0.50, 0.35, 0.22, 1)
    br.inputs['Mortar'].default_value = (0.33, 0.27, 0.21, 1)
    l.new(mp.outputs['Vector'], br.inputs['Vector'])
    # grain
    mp2 = n.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1.0, 28.0, 1.0)
    l.new(mp.outputs['Vector'], mp2.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 8
    l.new(mp2.outputs['Vector'], nz.inputs['Vector'])
    mix = n.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs['Fac'].default_value = 0.6
    l.new(br.outputs['Color'], mix.inputs['Color1'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.62, 0.55, 0.48, 1); ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    l.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], mix.inputs['Color2'])
    hsv = n.new('ShaderNodeHueSaturation'); hsv.inputs['Value'].default_value = 1.05; hsv.inputs['Saturation'].default_value = 0.85
    l.new(mix.outputs['Color'], hsv.inputs['Color'])
    l.new(hsv.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.32
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
    l.new(br.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def tex_tile(name, c1, c2, size=0.60, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(9.5)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = n.new('ShaderNodeTexBrick'); br.offset = 0.0
    br.inputs['Brick Width'].default_value = size; br.inputs['Row Height'].default_value = size
    br.inputs['Mortar Size'].default_value = 0.003
    br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1)
    br.inputs['Mortar'].default_value = (c1[0]*0.8, c1[1]*0.8, c1[2]*0.8, 1)
    l.new(mp.outputs['Vector'], br.inputs['Vector'])
    l.new(br.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    return m

def glass_mat():
    m = bpy.data.materials.new('vidro'); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    out = n['Material Output']; n.remove(n['Principled BSDF'])
    g = n.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = 1.5; g.inputs['Roughness'].default_value = 0.0
    g.inputs['Color'].default_value = (0.92, 0.96, 0.95, 1)
    tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.93, 0.96, 0.95, 1)
    lp = n.new('ShaderNodeLightPath')
    mx = n.new('ShaderNodeMixShader')
    mx2 = n.new('ShaderNodeMixShader')
    # camera rays: mostly transparent with a bit of reflection
    gl = n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.0
    fr = n.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    l.new(fr.outputs['Fac'], mx2.inputs['Fac']); l.new(tr.outputs['BSDF'], mx2.inputs[1]); l.new(gl.outputs['BSDF'], mx2.inputs[2])
    l.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    tr2 = n.new('ShaderNodeBsdfTransparent'); tr2.inputs['Color'].default_value = (0.9, 0.93, 0.92, 1)
    l.new(tr2.outputs['BSDF'], mx.inputs[1]); l.new(mx2.outputs['Shader'], mx.inputs[2])
    l.new(mx.outputs['Shader'], out.inputs['Surface'])
    m.blend_method = 'BLEND'
    return m

def fabric(name, color, rough=0.95):
    m = mat(name, color, rough)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Sheen Weight'].default_value = 0.6 if 'Sheen Weight' in b.inputs else 0
    return m

def wood(name, c1, c2, scale=(1, 30, 1), rough=0.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4; nz.inputs['Detail'].default_value = 10
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1)
    l.new(nz.outputs['Fac'], r.inputs['Fac']); l.new(r.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    return m

M = {
    'wall': mat('parede_branca_fosca', (0.83, 0.83, 0.81), 0.92),
    'ceil': mat('forro_gesso_branco', (0.86, 0.86, 0.85), 0.95),
    'floor': tex_floor(),
    'sacada': tex_tile('porcelanato_externo', (0.62, 0.60, 0.56), (0.66, 0.64, 0.60), 0.60, 0.7),
    'alu': mat('aluminio_grafite', (0.045, 0.045, 0.048), 0.35, 0.8),
    'glass': glass_mat(),
    'slab': mat('concreto_pintado', (0.80, 0.80, 0.78), 0.9),
    'oak': wood('carvalho', (0.48, 0.34, 0.21), (0.62, 0.47, 0.31)),
    'oak_light': wood('carvalho_claro', (0.60, 0.46, 0.32), (0.74, 0.60, 0.44)),
    'linen': fabric('linho_areia', (0.62, 0.56, 0.47)),
    'linen_light': fabric('linho_claro', (0.80, 0.76, 0.70)),
    'boucle': fabric('boucle_off', (0.78, 0.75, 0.69)),
    'bedding': fabric('roupa_cama_branca', (0.88, 0.87, 0.84), 0.9),
    'throw': fabric('manta_terracota', (0.45, 0.28, 0.18)),
    'rug': fabric('tapete_juta', (0.55, 0.47, 0.36), 1.0),
    'cab': mat('marcenaria_off', (0.70, 0.67, 0.62), 0.55),
    'quartz': mat('quartzo_branco', (0.85, 0.84, 0.81), 0.2),
    'steel': mat('inox', (0.75, 0.75, 0.74), 0.25, 1.0),
    'blackglass': mat('vitro_preto', (0.01, 0.01, 0.01), 0.08),
    'tv': mat('tv', (0.005, 0.005, 0.006), 0.15),
    'curtain': None,
    'ground': mat('entorno', (0.30, 0.32, 0.28), 1.0),
    'plant': fabric('folhagem', (0.08, 0.16, 0.06), 0.7),
    'pot': mat('vaso_ceramica', (0.55, 0.50, 0.44), 0.6),
    'ceramic': mat('ceramica', (0.80, 0.78, 0.73), 0.35),
}
cm = bpy.data.materials.new('cortina_voil'); cm.use_nodes = True
n = cm.node_tree.nodes; l = cm.node_tree.links; out = n['Material Output']; n.remove(n['Principled BSDF'])
tl = n.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (0.95, 0.94, 0.91, 1)
tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.45
l.new(tl.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs['Surface'])
M['curtain'] = cm

# ---------------- geometry helpers ----------------
def prism(name, ext, holes, z0, z1, material, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = [ext] + holes
    def ccw(r):
        a = sum((r[i][0]*r[(i+1) % len(r)][1] - r[(i+1) % len(r)][0]*r[i][1]) for i in range(len(r)))
        return a > 0
    vb, vt = [], []
    for k, r in enumerate(rings):
        r = list(r)
        if (k == 0) != ccw(r): r = r[::-1]
        b_ = [bm.verts.new((x, y, z0)) for x, y in r]; t_ = [bm.verts.new((x, y, z1)) for x, y in r]
        vb.append(b_); vt.append(t_)
        for i in range(len(r)):
            j = (i+1) % len(r)
            bm.faces.new((b_[i], b_[j], t_[j], t_[i]))
    flat_b = [v for ring in vb for v in ring]; flat_t = [v for ring in vt for v in ring]
    tris = geometry.tessellate_polygon([[Vector((v.co.x, v.co.y, 0)) for v in ring] for ring in vb])
    for a, b, c in tris:
        bm.faces.new((flat_t[a], flat_t[b], flat_t[c]))
        try: bm.faces.new((flat_b[c], flat_b[b], flat_b[a]))
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.data.materials.append(material)
    if bevel:
        md = ob.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    return ob

def box(name, c, s, material, rotz=0.0, bevel=0.006, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    ob = bpy.context.active_object; ob.name = name
    ob.scale = s; ob.rotation_euler[2] = rotz
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(material)
    if bevel:
        md = ob.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = seg
    return ob

def cyl(name, c, r, h, material, verts=48, bevel=0.004):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=c)
    ob = bpy.context.active_object; ob.name = name; ob.data.materials.append(material)
    if bevel:
        md = ob.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 2
    bpy.ops.object.shade_smooth()
    return ob

def seg_box(name, a, b, t, z0, z1, material, off=0.0, bevel=0.0):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
    nx, ny = -dy/L, dx/L
    c = ((ax+bx)/2 + nx*off, (ay+by)/2 + ny*off, (z0+z1)/2)
    return box(name, c, (L, t, z1-z0), material, ang, bevel)

def along(a, b, f):
    return (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)

# ---------------- architecture (R08) ----------------
for i, w in enumerate(D['walls']):
    prism(f'parede_{i}', w['ext'], w['holes'], 0.0, PD, M['wall'])
for i, p in enumerate(D['interior']):
    prism(f'piso_{i}', p['ext'], p['holes'], -0.05, 0.0, M['floor'])
for i, p in enumerate(D['sacada']):
    prism(f'sacada_{i}', p['ext'], p['holes'], -0.25, -0.02, M['sacada'])
    prism(f'laje_sup_{i}', p['ext'], p['holes'], 2.80, 3.05, M['slab'])
for i, p in enumerate(D['ceil']):
    prism(f'forro_{i}', p['ext'], p['holes'], PD, PD+0.04, M['ceil'])
for i, p in enumerate(D['strips']):
    prism(f'cortineiro_{i}', p['ext'], p['holes'], PD+0.15, PD+0.18, M['ceil'])
for i, p in enumerate(D['rodape']):
    prism(f'rodape_{i}', p['ext'], p['holes'], 0.0, 0.07, M['floor'])
# slab above interior (closes light leaks)
for i, p in enumerate(D['interior']):
    prism(f'laje_{i}', p['ext'], p['holes'], 3.00, 3.10, M['slab'])

# openings: frames, glass, headers, sills
for k, o in D['open'].items():
    a, b, t = o['a'], o['b'], o['t']; sill, head = o['sill'], o['head']
    seg_box(f'{k}_verga', a, b, t+0.02, head, PD+0.20, M['wall'])
    if sill > 0:
        seg_box(f'{k}_peitoril', a, b, t+0.02, 0.0, sill, M['wall'])
        seg_box(f'{k}_soleira', a, b, t+0.06, sill-0.02, sill, M['quartz'], off=0.0)
    # frame perimeter
    fw = 0.05
    seg_box(f'{k}_marco_inf', a, b, 0.08, sill, sill+fw, M['alu'])
    seg_box(f'{k}_marco_sup', a, b, 0.08, head-fw, head, M['alu'])
    n = o['leaves']
    for j in range(n+1):
        f = j/n; p = along(a, b, f)
        ax_, ay_ = a; bx_, by_ = b; L = math.hypot(bx_-ax_, by_-ay_)
        d = ((bx_-ax_)/L*0.03, (by_-ay_)/L*0.03)
        q0 = (p[0]-d[0], p[1]-d[1]); q1 = (p[0]+d[0], p[1]+d[1])
        seg_box(f'{k}_montante_{j}', q0, q1, 0.08, sill, head, M['alu'])
    # glass: two planes offset (sliding)
    for j in range(n):
        f0, f1 = j/n, (j+1)/n
        off = 0.02 if j % 2 == 0 else -0.02
        seg_box(f'{k}_vidro_{j}', along(a, b, f0), along(a, b, f1), 0.008, sill+fw, head-fw, M['glass'], off=off)
    # portal light
    ax_, ay_ = a; bx_, by_ = b; L = math.hypot(bx_-ax_, by_-ay_)
    nx, ny = -(by_-ay_)/L, (bx_-ax_)/L
    if k == 'PJ2': nx, ny = -nx, -ny
    c = ((ax_+bx_)/2 - nx*0.25, (ay_+by_)/2 - ny*0.25, (sill+head)/2)
    ld = bpy.data.lights.new(f'portal_{k}', 'AREA'); ld.shape = 'RECTANGLE'
    ld.size = L; ld.size_y = head-sill; ld.cycles.is_portal = True
    lo = bpy.data.objects.new(f'portal_{k}', ld); sc.collection.objects.link(lo)
    lo.location = c
    # area light faces -Z; rotate so it faces inward (+n)
    lo.rotation_euler = (math.radians(90), 0, math.atan2(ny, nx) - math.radians(90))
    lo.rotation_euler = Vector((0, 0, -1)).rotation_difference(Vector((nx, ny, 0))).to_euler()
    lo.rotation_euler.rotate_axis('Z', 0)

# interior door headers (vergas) - premissa 2,10 m
seg_box('verga_porta_suite', (7.07, 7.02), (7.83, 7.02), 0.15, 2.10, PD+0.1, M['wall'])
seg_box('verga_passagem_hall', (8.03, 7.09), (8.03, 8.07), 0.18, 2.10, PD+0.1, M['wall'])
# suite door leaf (open, against wall)
box('porta_suite', (7.80, 6.58, 1.05), (0.035, 0.76, 2.10), M['wall'], 0, 0.003)

# guardrail (vidro) along slab edge
E = D['edge']
for i in range(len(E)-1):
    a, b = E[i], E[i+1]
    seg_box(f'gc_vidro_{i}', a, b, 0.016, 0.03, 1.10, M['glass'], off=0.06)
    seg_box(f'gc_perfil_{i}', a, b, 0.06, -0.02, 0.06, M['alu'], off=0.06)
    seg_box(f'borda_laje_{i}', a, b, 0.12, -0.25, 0.0, M['slab'], off=0.0)
t_ = D['terraco']
prism('terraco', t_['ext'], [], -0.25, -0.02, M['sacada'])
prism('terraco_laje_sup', t_['ext'], [], 2.80, 3.05, M['slab'])
E2 = D['edge2']
for i in range(len(E2)-1):
    a, b = E2[i], E2[i+1]
    seg_box(f'gc2_vidro_{i}', a, b, 0.016, 0.03, 1.10, M['glass'], off=-0.06)
    seg_box(f'gc2_perfil_{i}', a, b, 0.06, -0.02, 0.06, M['alu'], off=-0.06)
    seg_box(f'borda2_laje_{i}', a, b, 0.12, -0.25, 0.0, M['slab'])
    seg_box(f'borda2_sup_{i}', a, b, 0.12, 2.80, 3.05, M['slab'])
for i in range(len(E)-1):
    seg_box(f'borda_sup_{i}', E[i], E[i+1], 0.12, 2.80, 3.05, M['slab'])
# exterior ground far below
bpy.ops.mesh.primitive_plane_add(size=400, location=(8, -50, -11)); g = bpy.context.active_object; g.data.materials.append(M['ground'])

# ---------------- furniture (positions from R08 plan) ----------------
# LIVING
# TV rack / painel on suite-living wall (x 8.13-8.57, y 3.55-5.90)
box('rack', (8.36, 4.72, 0.22), (0.42, 2.30, 0.40), M['oak'], 0, 0.008)
box('rack_rodape', (8.36, 4.72, 0.02), (0.38, 2.26, 0.04), M['alu'], 0, 0.002)
box('tv', (8.165, 4.72, 1.22), (0.035, 1.45, 0.83), M['tv'], 0, 0.004)
# sofa (x 9.80-10.79, y 3.96-5.76), back on east side, faces west
sx0, sx1, sy0, sy1 = 9.80, 10.79, 3.96, 5.76
box('sofa_base', ((sx0+sx1)/2, (sy0+sy1)/2, 0.20), (sx1-sx0, sy1-sy0, 0.24), M['linen'], 0, 0.03, 4)
box('sofa_encosto', (sx1-0.11, (sy0+sy1)/2, 0.52), (0.22, sy1-sy0, 0.42), M['linen'], 0, 0.05, 4)
for yy in (sy0+0.09, sy1-0.09):
    box('sofa_braco', ((sx0+sx1)/2, yy, 0.42), (sx1-sx0, 0.18, 0.28), M['linen'], 0, 0.05, 4)
for k2 in range(2):
    y0 = sy0+0.18 + k2*((sy1-sy0-0.36)/2)
    box(f'sofa_assento_{k2}', ((sx0+sx1-0.22)/2, y0+(sy1-sy0-0.36)/4, 0.39), (sx1-sx0-0.22, (sy1-sy0-0.36)/2-0.01, 0.14), M['linen'], 0, 0.04, 4)
    box(f'sofa_almof_{k2}', (sx1-0.27, y0+(sy1-sy0-0.36)/4, 0.62), (0.14, (sy1-sy0-0.36)/2-0.06, 0.36), M['linen_light'], math.radians(0), 0.05, 4)
# aparador atras do sofa (x 10.79-11.15)
box('aparador', (10.97, 4.86, 0.37), (0.34, 1.75, 0.04), M['oak'], 0, 0.004)
for yy in (4.06, 5.66):
    box('aparador_pe', (10.97, yy, 0.18), (0.30, 0.04, 0.36), M['oak'], 0, 0.003)
cyl('vaso_aparador', (10.97, 5.30, 0.52), 0.07, 0.26, M['ceramic'])
# coffee table + rug
cyl('mesa_centro', (9.20, 4.86, 0.36), 0.38, 0.04, M['oak'])
cyl('mesa_centro_base', (9.20, 4.86, 0.17), 0.28, 0.34, M['oak'], bevel=0)
box('tapete_living', (9.45, 4.86, 0.006), (2.1, 2.5, 0.012), M['rug'], 0, 0.004)
# dining: round table D0.80 at (9.28, 6.90), 4 chairs at 45 deg
cyl('mesa_jantar_tampo', (9.28, 6.90, 0.745), 0.40, 0.03, M['oak_light'])
cyl('mesa_jantar_pe', (9.28, 6.90, 0.37), 0.05, 0.72, M['alu'], bevel=0)
cyl('mesa_jantar_base', (9.28, 6.90, 0.01), 0.24, 0.02, M['alu'])
cyl('fruteira', (9.28, 6.90, 0.79), 0.13, 0.06, M['ceramic'])
for k2, ang in enumerate((45, 135, 225, 315)):
    a = math.radians(ang); cx = 9.28 + math.cos(a)*0.52; cy = 6.90 + math.sin(a)*0.52
    rz = a
    box(f'cadeira_assento_{k2}', (cx, cy, 0.45), (0.44, 0.44, 0.05), M['boucle'], rz, 0.02, 3)
    bx_ = 9.28 + math.cos(a)*0.73; by_ = 6.90 + math.sin(a)*0.73
    box(f'cadeira_encosto_{k2}', (bx_, by_, 0.68), (0.03, 0.42, 0.40), M['oak_light'], rz, 0.01)
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            px = cx + math.cos(rz)*dx - math.sin(rz)*dy; py = cy + math.sin(rz)*dx + math.cos(rz)*dy
            box(f'cadeira_pe_{k2}', (px, py, 0.21), (0.03, 0.03, 0.42), M['oak_light'], rz, 0.004)
# KITCHEN (nova proposta): parede atras da antiga geladeira removida (x 10.55-11.57);
# torre de quentes + geladeira na parede norte, bancada molhada/coccao na parede leste (divisa), ilha com banquetas
box('coz_torre', (12.515, 7.18, 1.10), (1.53, 0.60, 2.20), M['cab'], 0, 0.003)
for xx in (11.95, 12.55, 13.05):
    box('coz_torre_puxador', (xx, 6.875, 1.10), (0.012, 0.012, 1.20), M['alu'], 0, 0)
box('forno', (12.25, 6.877, 1.20), (0.58, 0.01, 0.58), M['blackglass'], 0, 0.002)
box('micro', (12.25, 6.877, 1.62), (0.58, 0.01, 0.38), M['blackglass'], 0, 0.002)
box('coz_leste_base', (12.98, 5.96, 0.44), (0.58, 1.80, 0.80), M['cab'], 0, 0.003)
box('coz_leste_tampo', (12.97, 5.96, 0.87), (0.62, 1.82, 0.03), M['quartz'], 0, 0.002)
box('coz_frontao', (13.265, 5.96, 1.18), (0.02, 1.82, 0.60), M['quartz'], 0, 0.002)
for yy in (5.25, 5.70, 6.15, 6.60):
    box('coz_puxador', (12.675, yy, 0.80), (0.01, 0.30, 0.012), M['alu'], 0, 0)
box('cuba', (12.98, 6.35, 0.86), (0.40, 0.55, 0.02), M['steel'], 0, 0.004)
cyl('torneira', (13.18, 6.35, 0.99), 0.012, 0.24, M['steel'], 16, 0)
box('cooktop', (12.97, 5.45, 0.887), (0.50, 0.60, 0.006), M['blackglass'], 0, 0.002)
box('coifa', (12.98, 5.45, 2.20), (0.50, 0.60, 0.10), M['steel'], 0, 0.003)
box('coz_superior', (13.10, 6.35, 1.85), (0.35, 0.70, 0.60), M['cab'], 0, 0.003)
# ilha 0,75 x 1,00 com tampo em balanco para banquetas (lado oeste)
box('ilha_base', (11.375, 6.30, 0.44), (0.60, 1.00, 0.86), M['cab'], 0, 0.003)
box('ilha_tampo', (11.30, 6.30, 0.885), (0.80, 1.08, 0.04), M['quartz'], 0, 0.003)
for k2, yy in enumerate((6.00, 6.55)):
    cyl(f'banqueta_assento_{k2}', (10.76, yy, 0.65), 0.17, 0.05, M['boucle'], 32, 0.01)
    cyl(f'banqueta_pe_{k2}', (10.76, yy, 0.32), 0.02, 0.62, M['alu'], 12, 0)
    cyl(f'banqueta_base_{k2}', (10.76, yy, 0.01), 0.16, 0.02, M['alu'], 32, 0.003)
for k2, yy in enumerate((6.05, 6.55)):
    cyl(f'pendente_{k2}', (11.30, yy, 1.85), 0.11, 0.16, M['ceramic'], 32, 0.01)
    cyl(f'pendente_fio_{k2}', (11.30, yy, 2.27), 0.003, 0.68, M['alu'], 8, 0)
# SACADA: duas poltronas externas (hachuras na planta) + vaso
for k2, (x, y) in enumerate(((11.55, 3.35), (12.30, 3.50))):
    box(f'poltrona_ext_{k2}', (x, y, 0.22), (0.62, 0.62, 0.40), M['oak'], math.radians(-20), 0.03, 3)
    box(f'poltrona_ext_alm_{k2}', (x, y, 0.45), (0.56, 0.56, 0.10), M['linen_light'], math.radians(-20), 0.04, 3)
cyl('vaso_sacada', (8.70, 2.80, 0.28), 0.22, 0.56, M['pot'])
cyl('planta_sacada', (8.70, 2.80, 0.85), 0.30, 0.65, M['plant'], 12, 0.1)

# SUITE: bed x 6.06-7.92, y 3.90-5.30 (head east)
bx0, bx1, by0, by1 = 6.06, 7.86, 3.90, 5.30
box('cama_base', ((bx0+bx1)/2, (by0+by1)/2, 0.17), (bx1-bx0-0.05, by1-by0, 0.30), M['linen'], 0, 0.02, 3)
box('colchao', ((bx0+bx1)/2, (by0+by1)/2, 0.42), (bx1-bx0-0.07, by1-by0-0.04, 0.22), M['bedding'], 0, 0.06, 4)
box('edredom', ((bx0+bx1)/2-0.25, (by0+by1)/2, 0.545), (bx1-bx0-0.55, by1-by0+0.04, 0.05), M['bedding'], 0, 0.025, 4)
box('peseira_manta', (bx0+0.32, (by0+by1)/2, 0.58), (0.45, by1-by0+0.06, 0.04), M['throw'], 0, 0.02, 3)
for yy in (4.25, 4.95):
    box('travesseiro', (7.55, yy, 0.62), (0.40, 0.62, 0.16), M['bedding'], 0, 0.07, 4)
box('almofada', (7.40, 4.60, 0.66), (0.14, 0.45, 0.28), M['linen'], 0, 0.06, 4)
box('cabeceira', (7.885, 4.60, 0.75), (0.06, 2.60, 1.10), M['linen_light'], 0, 0.02, 3)
for (y0, y1) in ((5.33, 5.90), (3.30, 3.87)):
    box('criado', (7.64, (y0+y1)/2, 0.26), (0.42, y1-y0, 0.48), M['oak'], 0, 0.005)
    cyl('abajur_base', (7.64, (y0+y1)/2, 0.60), 0.07, 0.20, M['ceramic'])
    cyl('abajur_cupula', (7.64, (y0+y1)/2, 0.80), 0.15, 0.20, M['linen_light'], 32, 0)
box('tapete_suite', (6.55, 4.60, 0.006), (1.6, 2.4, 0.012), M['rug'], 0, 0.004)
# desk along south wall (x ~3.3-4.9), chair
wang = math.atan2(2.89-2.47, 5.70-3.03)
box('escrivaninha', (4.10, 2.97, 0.74), (1.50, 0.50, 0.03), M['oak'], wang, 0.004)
for dx in (-0.70, 0.70):
    px = 4.10 + math.cos(wang)*dx; py = 2.97 + math.sin(wang)*dx
    box('escriv_pe', (px, py, 0.37), (0.03, 0.46, 0.72), M['oak'], wang, 0.003)
box('cadeira_escriv', (4.15, 3.40, 0.46), (0.46, 0.46, 0.06), M['boucle'], wang, 0.02, 3)
box('cadeira_escriv_enc', (4.17, 3.62, 0.70), (0.44, 0.04, 0.42), M['boucle'], wang, 0.02, 3)

# curtains (voil) in cortineiros
def curtain(name, a, b, f0, f1, inward_sign=1):
    ax, ay = a; bx, by = b; L = math.hypot(bx-ax, by-ay); nx, ny = -(by-ay)/L*inward_sign, (bx-ax)/L*inward_sign
    p0 = along(a, b, f0); p1 = along(a, b, f1)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    N = 60; folds = max(6, int(math.hypot(p1[0]-p0[0], p1[1]-p0[1])/0.07))
    rows = []
    for zi, z in enumerate((0.01, PD+0.14)):
        row = []
        for i in range(N+1):
            t = i/N; x = p0[0]+(p1[0]-p0[0])*t; y = p0[1]+(p1[1]-p0[1])*t
            w = 0.035*math.sin(t*folds*2*math.pi)
            off = 0.15 + w
            row.append(bm.verts.new((x+nx*off, y+ny*off, z)))
        rows.append(row)
    for i in range(N):
        bm.faces.new((rows[0][i], rows[0][i+1], rows[1][i+1], rows[1][i]))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.data.materials.append(M['curtain'])
    ob.modifiers.new('sub', 'SUBSURF').levels = 1
    for poly in ob.data.polygons: poly.use_smooth = True
o = D['open']
curtain('cortina_pj1_a', o['PJ1']['a'], o['PJ1']['b'], 0.00, 0.13)
curtain('cortina_pj1_b', o['PJ1']['a'], o['PJ1']['b'], 0.88, 1.00)
curtain('cortina_j02_a', o['J02']['a'], o['J02']['b'], 0.00, 0.16)
curtain('cortina_j02_b', o['J02']['a'], o['J02']['b'], 0.86, 1.00)
curtain('cortina_pj2_a', o['PJ2']['a'], o['PJ2']['b'], 0.00, 0.15, -1)
curtain('cortina_pj2_b', o['PJ2']['a'], o['PJ2']['b'], 0.85, 1.00, -1)

# ---------------- world / render ----------------
w = bpy.data.worlds.new('ceu'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes['Background']
sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA' if 'NISHITA' in [i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items] else 'SINGLE_SCATTERING'
sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(70)  # sol por tras/lateral: sem mancha direta forte
for _k,_v in (('altitude',30),('air_density',1.2),('dust_density',1.5),('aerosol_density',1.5),('sun_intensity',0.6)):
    if hasattr(sky,_k): setattr(sky,_k,_v)
nt.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.45

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = DENOISE
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 5; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 12
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.sample_clamp_indirect = 8
sc.render.resolution_x = RES; sc.render.resolution_y = int(RES*9/16)
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = float(ARGS[4]) if len(ARGS) > 4 else 1.0

CAMS = {
    # name: (pos, target, lens_mm, shift_y)
    'living': ((9.80, 8.45, 1.40), (10.70, 3.50, 1.40), 18, -0.05),   # porta de entrada -> sacada/rua
    'suite': ((7.45, 6.80, 1.40), (3.40, 2.75, 1.40), 18, -0.05),     # porta da suite -> PJ2/PJ3(ex-J02)/fachada
}
pos, tgt, lens, shy = CAMS[CAM]
cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36; cd.shift_y = shy
cd.clip_start = 0.05
co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co
co.location = pos
d = Vector(tgt) - Vector(pos)
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = OUT
sc.render.image_settings.file_format = 'PNG'
if '--save' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.png', '.blend'))
bpy.ops.render.render(write_still=True)
print('RENDERED', OUT)
