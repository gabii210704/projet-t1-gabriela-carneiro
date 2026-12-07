import bpy, bmesh, sys, os, math, mathutils
from mathutils import Vector

args = sys.argv[sys.argv.index('--')+1:]
FBX, OUT_GLB, PREVIEW = args[0], args[1], args[2] if len(args) > 2 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)
scn = bpy.context.scene
for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
    bpy.data.objects.remove(o)

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+0.055)/1.055)**2.4 if x > 0.04045 else x/12.92 for x in c) + (1.0,)

def mat(name, hexc, rough=0.7, emit=None, strength=0.0, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexc)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = srgb(emit)
        b.inputs['Emission Strength'].default_value = strength
    return m

M = dict(
    frame=mat('bed_frame', '#d9c3a5', 0.6),          # chêne clair
    sheet=mat('bed_sheet', '#f7f4ef', 0.9),
    duvet=mat('bed_duvet', '#ece6dc', 0.95),          # lin crème
    fold=mat('bed_fold', '#d8a7a2', 0.95),            # rose poudré
    caramel=mat('caramel', '#6b1f2d', 0.9),   # bordeaux (ancien caramel)
    sage=mat('sage', '#93a684', 0.9),
    leaf=mat('leaf', '#5f7d4c', 0.7), leaf2=mat('leaf2', '#7f9a62', 0.7),
    terracotta=mat('terracotta', '#b5694a', 0.8),
    pillow=mat('bed_pillow', '#faf8f4', 0.95),
    accent=mat('bed_accent', '#c9785a', 0.9),         # terracotta
    head=mat('bed_headboard', '#e7ded3', 0.95),       # bouclette
    wood=mat('bed_wood', '#c99c74', 0.6),
    gold=mat('bed_gold', '#d9b27a', 0.35, metal=0.8),
    night=mat('bed_nightstand', '#f2eee8', 0.55),
    gap=mat('bed_gap', '#a89a8c', 0.8),
    rug=mat('bed_rug', '#e4ddd2', 1.0),
    lamp=mat('lamp_warm', '#ffe9d2', 0.5, '#ffb877', 3.0),
    lampbase=mat('bed_lampbase', '#e9e1d6', 0.5),
    wall=mat('wall_main', '#efebe6', 0.9),
    accentwall=mat('wall_accent', '#bfc6b3', 0.9),    # sauge
    mirror=mat('mirror', '#c9cfd3', 0.32, metal=0.6),
    fairy=mat('fairy', '#fff1d0', 0.4, '#ffcf87', 12.0),
    wire=mat('bed_wire', '#6d5560', 0.6),
    art1=mat('bed_art1', '#c7b8e0', 0.8), art2=mat('bed_art2', '#e8c4a8', 0.8), art3=mat('bed_art3', '#9fae94', 0.8),
    led=mat('led_pink', '#ff5fa2', 0.5, '#ff3d8e', 8.0),
)

alcove = bpy.data.objects.new('ALCOVE', None); scn.collection.objects.link(alcove)
closed_back = bpy.data.objects.new('CLOSED_BACK', None); scn.collection.objects.link(closed_back)

def finish(o, parent=alcove, bevel=0.0, seg=3, subd=0, shade=True):
    scn.collection.objects.link(o)
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'NONE'
    if subd:
        md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = subd
    if shade:
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def box(name, mn, mx, m, **kw):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector([mn[i] + (v.co[i]+0.5)*(mx[i]-mn[i]) for i in range(3)])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(m)
    kw.setdefault('shade', bool(kw.get('bevel') or kw.get('subd')))
    return finish(o, **kw)

def sphere(name, c, r, m, scale=(1, 1, 1), **kw):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x*scale[0], v.co.y*scale[1], v.co.z*scale[2])) + Vector(c)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(m)
    return finish(o, **kw)

def cyl(name, c, r, h, m, seg=24, **kw):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    for v in bm.verts: v.co += Vector(c)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(m)
    return finish(o, **kw)

def empty(name, p, parent=None):
    e = bpy.data.objects.new(name, None); e.location = p; scn.collection.objects.link(e)
    if parent: e.parent = parent
    return e

# ---------- 0. Désaturer les roses des atlas (DA plus moderne) ----------
import numpy as np, tempfile
TMP = tempfile.mkdtemp()
def recolor(matname, keep):
    imgs = {}
    for n in bpy.data.materials[matname].node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image: imgs.setdefault(n.image.filepath, []).append(n)
    for fp, nodes in imgs.items():
        im = nodes[0].image
        w, h = im.size
        px = np.empty(w*h*4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, 4)
        r, g, b = px[:, 0], px[:, 1], px[:, 2]
        pink = (g < r - 0.05) & (g < b + 0.02)          # magenta / rose / lilas
        lum = 0.3*r + 0.59*g + 0.11*b
        neutral = np.stack([lum*1.03, lum*1.0, lum*0.96], 1)
        k = np.where(pink, keep, 1.0)[:, None]
        px[:, :3] = np.clip(neutral + (px[:, :3] - neutral) * k, 0, 1)
        out = os.path.join(TMP, matname + '.png')
        new = bpy.data.images.new(matname + '_mod', w, h, alpha=True)
        new.pixels.foreach_set(px.ravel()); new.filepath_raw = out; new.file_format = 'PNG'; new.save()
        new.alpha_mode = im.alpha_mode
        for n in nodes: n.image = new
recolor('ОТ2', 0.28)
recolor('jn2', 0.45)

shell = bpy.data.objects['Cube']
bm = bmesh.new(); bm.from_mesh(shell.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.normal.z > 0.9 and f.calc_center_median().z < 0.1)], context='FACES')
bm.to_mesh(shell.data); bm.free()

# ---------- 1. Remplacer la fenêtre par une ouverture ----------
win = bpy.data.objects['Cube.001']
wall_mat = win.material_slots[0].material
# UV d'un point "mur rose uni" : centre UV de la face fenêtre la plus haute (mur)
bm = bmesh.new(); bm.from_mesh(win.data); uvl = bm.loops.layers.uv.active
wall_face = max([f for f in bm.faces if f.material_index == 0 and abs(f.normal.y + 1) < 0.01], key=lambda f: f.calc_center_median().z)
WALL_UV = sum((l[uvl].uv for l in wall_face.loops), mathutils.Vector((0, 0))) / len(wall_face.loops)
bm.free()

floor_src = bpy.data.objects['Cube']
bm = bmesh.new(); bm.from_mesh(floor_src.data); bm.transform(floor_src.matrix_world); uvl = bm.loops.layers.uv.active
ff = [f for f in bm.faces if f.normal.z > 0.9 and f.calc_center_median().z < 0.1][0]
# bilinéaire : coin (x,y) -> uv
FLOOR = [(l.vert.co.copy(), l[uvl].uv.copy()) for l in ff.loops]
bm.free()
def floor_uv(x, y):
    xs = [p.x for p, _ in FLOOR]; ys = [p.y for p, _ in FLOOR]
    u = (x - min(xs))/(max(xs)-min(xs)); v = (y - min(ys))/(max(ys)-min(ys))
    def at(px, py):
        return min(FLOOR, key=lambda t: (t[0].x-px)**2+(t[0].y-py)**2)[1]
    a, b = at(min(xs), min(ys)), at(max(xs), min(ys))
    c, d = at(min(xs), max(ys)), at(max(xs), max(ys))
    # répète le parquet (le motif se raccorde visuellement) : on reboucle v
    v = v % 1.0 if v <= 1 else (v - 1.0)
    return a.lerp(b, u).lerp(c.lerp(d, u), v)

bpy.data.objects.remove(win)

def uv_box(name, mn, mx, uvfun, m=wall_mat, parent=alcove):
    o = box(name, mn, mx, m, parent=parent, shade=False)
    me = o.data; me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            me.uv_layers[0].data[li].uv = uvfun(co)
    return o

Y0, Y1, Z1 = 2.21, 2.37, 3.30
AY = 4.97
W = M['wall']
# coque : mur gauche continu (pièce + coin nuit) et mur du fond, bien d'équerre
box('wall_left', (-2.31, -2.21, 0.0), (-2.21, Y1, Z1), W, parent=None)
box('wall_left_cap', (-2.31, -2.21, Z1), (-2.21, Y1, Z1 + 0.01), M['night'], parent=None)
box('alcove_wall_left', (-2.31, Y1, 0.0), (-2.21, AY + 0.10, Z1), W)          # visible seulement rideau ouvert
box('alcove_wall_left_cap', (-2.31, Y1, Z1), (-2.21, AY + 0.10, Z1 + 0.01), M['night'])
# cloison fine : poteaux + linteau, le rideau pend dessous
box('divider_L', (-2.21, Y0, 0.0), (-1.96, Y1, 3.12), W, parent=None)
box('divider_R', (1.96, Y0, 0.0), (2.21, Y1, 3.12), W, parent=None)
box('divider_top', (-2.21, 2.11, 3.12), (2.21, Y1, Z1), W, parent=None)
# fond derrière le rideau fermé (rétroéclairé dans le viewer)
box('closed_back', (-1.96, Y1-0.02, 0.0), (1.96, Y1, 3.12), mat('closed_back', '#f3ece4', 0.9), parent=closed_back)

# ---------- 2. Alcôve ----------
uv_box('alcove_floor', (-2.21, Y0, -0.01), (2.21, AY, 0.01), lambda co: floor_uv(co.x, co.y - (AY - Y0) * 0 + 0))
box('alcove_wall_back', (-2.31, AY, 0.0), (2.21, AY + 0.10, Z1), M['accentwall'])
box('alcove_wall_back_cap', (-2.31, AY, Z1), (2.21, AY + 0.10, Z1 + 0.01), M['night'])
# miroir arche sur le mur gauche du coin nuit
def arch(name, x0, x1, yc, hw, z0, zs, m, seg=32):
    pts = [(yc - hw, z0), (yc + hw, z0)]
    pts += [(yc + hw*math.cos(math.pi*i/seg), zs + hw*math.sin(math.pi*i/seg)) for i in range(seg+1)]
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x0, y, z)) for y, z in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.x = x1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(m)
    return finish(o, shade=False)
arch('mirror_frame', -2.21, -2.18, 4.47, 0.38, 0.05, 1.55, M['gold'])
arch('mirror_glass', -2.18, -2.172, 4.47, 0.335, 0.10, 1.55, M['mirror'])
box('alcove_base_left', (-2.21, Y1, 0.0), (-2.17, AY, 0.12), M['night'])
box('alcove_base_back', (-2.21, AY - 0.04, 0.0), (2.21, AY, 0.12), M['night'])

# lit
BX0, BX1, BY0, BY1 = -0.82, 0.82, 2.86, 4.88
for i, (x, y) in enumerate([(BX0+0.08, BY0+0.08), (BX1-0.08, BY0+0.08), (BX0+0.08, BY1-0.08), (BX1-0.08, BY1-0.08)]):
    cyl(f'bed_leg{i}', (x, y, 0.06), 0.03, 0.12, M['gold'], seg=12)
box('bed_base', (BX0-0.03, BY0-0.03, 0.12), (BX1+0.03, BY1, 0.36), M['frame'], bevel=0.04, seg=4)
box('bed_led', (BX0+0.05, BY0+0.05, 0.10), (BX1-0.05, BY1-0.1, 0.115), M['led'])
box('bed_mattress', (BX0, BY0, 0.36), (BX1, BY1-0.02, 0.58), M['sheet'], bevel=0.06, seg=4)
for i, x in enumerate((-0.40, 0.40)):
    p = box(f'bed_pillow{i}', (-0.32, -0.16, -0.11), (0.32, 0.16, 0.11), M['pillow'], bevel=0.09, seg=5, subd=1)
    p.location = (x + (0.05 if i else -0.02), 4.58 - (0.08 if i else 0), 0.70)
    p.rotation_euler = ((-0.35, 0.0, 0.12) if i == 0 else (0.15, 0.25, -0.38))
sphere('bed_cushion', (0.05, 4.28, 0.74), 0.14, M['fold'], scale=(1.25, 0.55, 1.0))
for nm, x, m_, rz in (('bed_cushion2', -0.32, M['caramel'], 0.12),):
    sq = box(nm, (-0.15, -0.05, -0.15), (0.15, 0.05, 0.15), m_, bevel=0.05, seg=4, subd=1)
    sq.location = (x, 4.33, 0.80); sq.rotation_euler = (-0.25, 0.0, rz)
# tête de lit capitonnée en bandes
for i in range(7):
    x = -0.84 + 0.12 + i * 0.24
    box(f'bed_head{i}', (x-0.115, 4.86, 0.30), (x+0.115, 4.97, 1.38), M['head'], bevel=0.11, seg=6)
# chevets + lampes champignon
for side, x in (('L', -1.30), ('R', 1.30)):
    box(f'night_{side}', (x-0.24, 4.50, 0.0), (x+0.24, 4.95, 0.52), M['night'], bevel=0.03, seg=3)
    box(f'night_gap_{side}', (x-0.22, 4.495, 0.26), (x+0.22, 4.50, 0.275), M['gap'])
    sphere(f'night_knob_{side}', (x, 4.48, 0.39), 0.022, M['gold'])
    cyl(f'lamp_stem_{side}', (x, 4.73, 0.62), 0.035, 0.20, M['lampbase'])
    sphere(f'lamp_base_{side}', (x, 4.73, 0.545), 0.08, M['lampbase'], scale=(1, 1, 0.4))
    shade = sphere(f'lamp_shade_{side}', (x, 4.73, 0.72), 0.15, M['lamp'], scale=(1, 1, 0.75))
    empty(f'LIGHT_bed_{side}', (x, 4.62, 0.76), alcove)
    # petits objets
    if side == 'L':
        pass
    else:
        cyl('night_cup', (x-0.12, 4.60, 0.57), 0.04, 0.10, M['accent'])

# guirlande lumineuse (3 festons)
pts = []
for k in range(3):
    xa, xb = -1.95 + k*1.3, -1.95 + (k+1)*1.3
    for j in range(11):
        t = j/10; x = xa + (xb-xa)*t; z = 2.42 - 0.28*math.sin(math.pi*t)
        if not (k > 0 and j == 0): pts.append(Vector((x, AY-0.06, z)))
cd = bpy.data.curves.new('fairy_wire', 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.004
sp = cd.splines.new('POLY'); sp.points.add(len(pts)-1)
for p, q in zip(sp.points, pts): p.co = (*q, 1)
wire = bpy.data.objects.new('fairy_wire', cd); wire.data.materials.append(M['wire']); finish(wire, shade=False)
for i, p in enumerate(pts[1:-1:2]):
    sphere(f'fairy_{i}', p - Vector((0, 0, 0.025)), 0.022, M['fairy'])
empty('LIGHT_fairy', (0.0, AY-0.5, 2.1), alcove)
empty('LIGHT_underbed', (0.0, 3.8, 0.06), alcove)

# plante en pot dans le coin
import random; random.seed(7)
PX, PY = 1.92, -1.92
cyl('plant_pot', (PX, PY, 0.17), 0.16, 0.34, M['terracotta'], parent=None)
for i in range(11):
    a = random.uniform(0, 2*math.pi); r = random.uniform(0.02, 0.16); z = random.uniform(0.55, 1.25)
    lf = sphere(f'plant_leaf{i}', (0, 0, 0), 0.11, M['leaf'] if i % 2 else M['leaf2'], scale=(0.45, 1.0, 0.18), parent=None)
    lf.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.5, 0.5), a)
    lf.location = (PX + r*math.cos(a), PY + r*math.sin(a), z)
cyl('plant_stem', (PX, PY, 0.7), 0.012, 0.8, M['leaf'], seg=8, parent=None)

# tapis + pouf au pied du lit
box('alcove_rug', (-1.25, 2.55, 0.01), (1.25, 3.55, 0.025), M['rug'], bevel=0.12, seg=6)
sphere('alcove_pouf', (1.86, 3.0, 0.18), 0.24, M['caramel'], scale=(1, 1, 0.72))


# ======================================================================
# ---------- 2b. Vie de la chambre : bureau, lit en bordel, vêtements, dressing
# ======================================================================
from mathutils import noise as mnoise
import random
random.seed(42)
def col(name, hexc, rough=0.85, metal=0.0):
    return mat(name, hexc, rough, metal=metal)

# --- retirer les deux écrans + le clavier
for n in ('Cube.010', 'Cube.011', 'Cube.012', 'Cube.013'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
o = bpy.data.objects['node_0.003']
bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
kill = [v for v in bm.verts if (lambda w: w.x > -1.53 and w.z < 1.03 and -0.41 < w.y < 0.14)(mw @ v.co)]
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()

# --- quad texturé (décal) : c centre, r = vecteur "droite", u = vecteur "haut" (vus de face)
def quad(key, c, r, u, w, h, parent=None, emit=False):
    c, r, u = Vector(c), Vector(r).normalized(), Vector(u).normalized()
    me = bpy.data.meshes.new('decal_' + key); bm = bmesh.new()
    pts = [c - r*w/2 - u*h/2, c + r*w/2 - u*h/2, c + r*w/2 + u*h/2, c - r*w/2 + u*h/2]
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    uvl = bm.loops.layers.uv.new('UVMap')
    for l, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uvl].uv = uv
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('decal_' + key, me)
    ob.data.materials.append(mat('decal_' + key, '#ffffff', 0.6))
    return finish(ob, parent=parent, shade=False)

# --- tissu : grille découpée selon un contour, épaisseur, froissage par bruit
def inpoly(x, y, poly):
    n = len(poly); ins = False; j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi): ins = not ins
        j = i
    return ins
def nearest_on_poly(x, y, poly):
    best, bd = (x, y), 1e9
    for i in range(len(poly)):
        ax, ay = poly[i]; bx, by = poly[(i + 1) % len(poly)]
        dx, dy = bx - ax, by - ay; L2 = dx*dx + dy*dy or 1e-9
        t = max(0, min(1, ((x - ax)*dx + (y - ay)*dy) / L2)); px, py = ax + t*dx, ay + t*dy
        d = (px - x)**2 + (py - y)**2
        if d < bd: bd, best = d, (px, py)
    return best
def cloth(name, m, x0, x1, y0, y1, n, hfun, poly=None, thick=0.02, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    keep = (lambda x, y: inpoly(x, y, poly)) if poly else None
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    nx = n; ny = max(2, int(n * (y1 - y0) / (x1 - x0)))
    vs = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            vs[i, j] = bm.verts.new((x, y, hfun(x, y)))
    for i in range(nx):
        for j in range(ny):
            cx = x0 + (x1 - x0) * (i + .5) / nx; cy = y0 + (y1 - y0) * (j + .5) / ny
            if keep and not keep(cx, cy): continue
            bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    if poly:   # bords lisses : on cale les sommets du bord sur le contour
        for v in [v for v in bm.verts if any(e.is_boundary for e in v.link_edges)]:
            px, py = nearest_on_poly(v.co.x, v.co.y, poly); v.co.x, v.co.y = px, py; v.co.z = hfun(px, py)
    if thick:
        ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        for v in [e for e in ret['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z -= thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.data.materials.append(m)
    ob.location = loc; ob.rotation_euler = rot
    return finish(ob, parent=parent, shade=True)
def wr(x, y, amp=0.012, k=9.0, seed=0.0):
    return amp * mnoise.noise(Vector((x * k, y * k, seed)))
def garment(name, poly, m, loc, rot, parent=None, amp=0.014, thick=0.012, n=34, scale=1.0):
    poly = [(a * scale, b * scale) for a, b in poly]
    xs = [a for a, _ in poly]; ys = [b for _, b in poly]; sd = random.random() * 50
    return cloth(name, m, min(xs), max(xs), min(ys), max(ys), n,
                 lambda x, y: wr(x, y, amp, 11, sd), poly=poly,
                 thick=thick, parent=parent, loc=loc, rot=rot)

TSHIRT = [(-0.14,-0.31),(0.14,-0.31),(0.14,0.13),(0.25,0.06),(0.31,0.17),(0.17,0.31),(0.06,0.29),(0,0.25),(-0.06,0.29),(-0.17,0.31),(-0.31,0.17),(-0.25,0.06),(-0.14,0.13)]
HOODIE = [(-0.17,-0.33),(0.17,-0.33),(0.17,0.12),(0.24,-0.25),(0.33,-0.22),(0.24,0.25),(0.13,0.31),(0.07,0.36),(0,0.38),(-0.07,0.36),(-0.13,0.31),(-0.24,0.25),(-0.33,-0.22),(-0.24,-0.25),(-0.17,0.12)]
JEANS = [(-0.2,0.5),(0.2,0.5),(0.22,-0.5),(0.05,-0.5),(0.0,0.1),(-0.05,-0.5),(-0.22,-0.5)]
DRESS = [(-0.09,0.5),(0.09,0.5),(0.12,0.22),(0.1,0.06),(0.26,-0.5),(-0.26,-0.5),(-0.1,0.06),(-0.12,0.22)]
JACKET = [(-0.18,-0.32),(0.18,-0.32),(0.19,0.1),(0.23,-0.3),(0.3,-0.28),(0.24,0.26),(0.12,0.32),(0.0,0.26),(-0.12,0.32),(-0.24,0.26),(-0.3,-0.28),(-0.23,-0.3),(-0.19,0.1)]
SOCK = [(-0.03,0.09),(0.03,0.09),(0.03,-0.03),(0.08,-0.06),(0.07,-0.1),(-0.03,-0.09)]

C = dict(
    denim=col('denim', '#4d6c92'), white=col('cloth_white', '#f1eee9'), sage=col('cloth_sage', '#8fa284'),
    blush=col('cloth_blush', '#d9a3a0'), caramel=col('cloth_caramel', '#6b1f2d'), black=col('cloth_black', '#2b2a2e'),
    cream=col('cloth_cream', '#e9dfcf'), laptop=col('laptop', '#b9bbc0', 0.35, 0.6), phone=col('phone', '#26262b', 0.3, 0.3),
    kraft=col('kraft', '#b88b5e', 0.9), paper=col('paper', '#f7f6f2', 0.95), yellow=col('postit_y', '#f2dc6b', 0.9),
    pinkpaper=col('postit_p', '#f2a8bd', 0.9), case=col('pencil_case', '#d7a6a4', 0.9), zip=col('zip', '#8a8a8a', 0.4, 0.6),
    cable=col('cable', '#f4f4f4', 0.5), mug=col('mug', '#c57b5c', 0.6), wicker=col('wicker', '#c9a27a', 0.9),
    sneaker=col('sneaker', '#f6f6f4', 0.7), sole=col('sole', '#d9d4cc', 0.8), bookred=col('book_red', '#a8493f', 0.7),
    pen1=col('pen_black', '#222222', 0.4), pen2=col('pen_blue', '#2f5fae', 0.4), pen3=col('pen_pink', '#e58aa8', 0.4), pen4=col('pen_yellow', '#f1c94b', 0.4),
)

# ---------- bureau (plateau z = 0.955)
DZ = 0.955
desk = None
# PC portable : repère local, écran vers -Y local ; tourné pour montrer le dos (stickers) à la vue iso
lap = bpy.data.objects.new('laptop', None); scn.collection.objects.link(lap)
lap.location = (-1.80, -0.42, DZ); lap.rotation_euler = (0, 0, math.radians(90))
box('laptop_base', (-0.165, -0.115, 0.0), (0.165, 0.115, 0.012), C['laptop'], parent=lap, bevel=0.004, seg=2)
quad('keys', (0, 0.01, 0.0125), (1, 0, 0), (0, 1, 0), 0.29, 0.12, parent=lap)
quad('trackpad', (0, -0.075, 0.0125), (1, 0, 0), (0, 1, 0), 0.11, 0.065, parent=lap)
lid = bpy.data.objects.new('laptop_lid', None); scn.collection.objects.link(lid); lid.parent = lap
lid.location = (0, 0.113, 0.012); lid.rotation_euler = (math.radians(-18), 0, 0)
box('laptop_lid_shell', (-0.165, -0.004, 0.0), (0.165, 0.004, 0.225), C['laptop'], parent=lid, bevel=0.003, seg=2)
quad('screen', (0, -0.0045, 0.115), (1, 0, 0), (0, 0, 1), 0.30, 0.19, parent=lid)
for k, (x, z, w) in {'st1': (-0.08, 0.15, 0.07), 'st2': (0.06, 0.08, 0.11), 'st3': (0.09, 0.17, 0.055), 'st4': (-0.07, 0.06, 0.06)}.items():
    quad(k, (x, 0.0045, z), (-1, 0, 0), (0, 0, 1), w, w if k != 'st2' else w * 0.42, parent=lid)

# téléphone en charge + câble jusqu'à la multiprise sous le bureau
ph_c, ph_r = Vector((-1.47, -1.16, DZ)), math.radians(28)
ph = bpy.data.objects.new('phone', None); scn.collection.objects.link(ph); ph.location = ph_c; ph.rotation_euler = (0, 0, ph_r)
box('phone_body', (-0.037, -0.077, 0.0), (0.037, 0.077, 0.009), C['phone'], parent=ph, bevel=0.006, seg=3)
quad('phone_screen', (0, 0, 0.0095), (1, 0, 0), (0, 1, 0), 0.066, 0.142, parent=ph)
rot = lambda v: Vector((v[0]*math.cos(ph_r) - v[1]*math.sin(ph_r), v[0]*math.sin(ph_r) + v[1]*math.cos(ph_r), 0))
p0 = ph_c + rot((0, -0.08)) + Vector((0, 0, 0.004))
pts = [p0, p0 + rot((0, -0.05)), Vector((-1.62, -1.36, DZ + 0.004)), Vector((-1.95, -1.42, DZ + 0.004)), Vector((-2.12, -1.40, DZ + 0.004)),
       Vector((-2.15, -1.40, DZ - 0.05)), Vector((-2.16, -1.40, 0.45)), Vector((-2.15, -1.38, 0.08))]
cdat = bpy.data.curves.new('phone_cable', 'CURVE'); cdat.dimensions = '3D'; cdat.bevel_depth = 0.0028; cdat.bevel_resolution = 2
sp = cdat.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
for q, v in zip(sp.points, pts): q.co = (*v, 1)
cab = bpy.data.objects.new('phone_cable', cdat); cab.data.materials.append(C['cable']); finish(cab, parent=None, shade=False)
box('multiplug', (-2.19, -1.55, 0.0), (-2.07, -1.25, 0.05), C['cable'], parent=None, bevel=0.01, seg=2)

# trousse + stylos, carnet, feuilles, post-it, mug, boulettes, chouchou
tr = bpy.data.objects.new('pencil_case', None); scn.collection.objects.link(tr); tr.location = (-1.93, -1.20, DZ); tr.rotation_euler = (0, 0, math.radians(72))
box('case_body', (-0.105, -0.04, 0.0), (0.105, 0.04, 0.07), C['case'], parent=tr, bevel=0.03, seg=5)
box('case_zip', (-0.1, -0.003, 0.068), (0.1, 0.003, 0.074), C['zip'], parent=tr)
for i, (m, x, y, a) in enumerate([(C['pen1'], -1.70, -1.28, 20), (C['pen2'], -1.66, -1.34, 95), (C['pen3'], -1.78, -1.05, -35), (C['pen4'], -1.60, -0.98, 60)]):
    pn = cyl(f'pen{i}', (0, 0, 0), 0.0045, 0.145, m, seg=10, parent=None)
    pn.rotation_euler = (0, math.pi/2, math.radians(a)); pn.location = (x, y, DZ + 0.005)
nb = bpy.data.objects.new('notebook', None); scn.collection.objects.link(nb); nb.location = (-1.50, -0.86, DZ); nb.rotation_euler = (0, 0, math.radians(-12))
box('notebook_cover', (-0.075, -0.105, 0.0), (0.075, 0.105, 0.016), C['kraft'], parent=nb, bevel=0.003, seg=2)
box('notebook_band', (0.045, -0.106, 0.0), (0.053, 0.106, 0.0175), C['pen1'], parent=nb)
for i, (x, y, a) in enumerate([(-1.47, -0.30, 14), (-1.58, 0.02, -22), (-1.42, -0.55, 40)]):
    sh = box(f'sheet{i}', (-0.105, -0.148, 0), (0.105, 0.148, 0.0015), C['paper'], parent=None)
    sh.location = (x, y, DZ + 0.001 + i * 0.0016); sh.rotation_euler = (0, 0, math.radians(a))
for i, (m, x, y, z, a) in enumerate([(C['yellow'], -1.40, -0.64, DZ + 0.006, 25), (C['pinkpaper'], -1.62, -1.02, DZ + 0.002, -10), (C['yellow'], -1.36, -0.20, DZ + 0.006, 60)]):
    pi_ = box(f'postit{i}', (-0.038, -0.038, 0), (0.038, 0.038, 0.002), m, parent=None); pi_.location = (x, y, z); pi_.rotation_euler = (0, 0, math.radians(a))
for i, (y, z, m) in enumerate([(-0.95, 1.18, C['yellow']), (-0.86, 1.10, C['pinkpaper']), (-1.04, 1.07, C['yellow'])]):
    box(f'wall_postit{i}', (-2.212, y - 0.038, z - 0.038), (-2.205, y + 0.038, z + 0.038), m, parent=None)
cyl('mug', (-2.00, -0.86, DZ + 0.048), 0.040, 0.095, C['mug'], seg=24, parent=None)
box('mug_handle', (-1.965, -0.868, DZ + 0.02), (-1.945, -0.852, DZ + 0.075), C['mug'], parent=None, bevel=0.006, seg=2)
for i, (x, y, z) in enumerate([(-1.36, -1.38, DZ + 0.03), (-0.95, -1.15, 0.03), (-0.82, -1.32, 0.03)]):
    cp = sphere(f'crumple{i}', (x, y, z), 0.03, C['paper'], parent=None)
    for v in cp.data.vertices: v.co += v.normal * 0.008 * mnoise.noise(v.co * 60)
bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.011, location=(-1.48, -0.84, DZ + 0.03))
tor = bpy.context.active_object; tor.name = 'scrunchie'; tor.data.materials.append(C['blush'])
for pg in tor.data.polygons: pg.use_smooth = True

# manuel d'histoire ouvert sur le bureau (page de droite : l'affiche "We Can Do It!")
hb = bpy.data.objects.new('history_book', None); scn.collection.objects.link(hb)
hb.location = (-1.43, 0.13, DZ + 0.004); hb.rotation_euler = (0, 0, math.radians(-6))
box('history_cover', (-0.13, -0.19, -0.004), (0.13, 0.19, 0.0), col('history_blue', '#2f4a6b', 0.7), parent=hb)
for side, key in ((-1, 'hist_l'), (1, 'hist_r')):
    a = math.radians(6) * side
    quad(key, (0, side * 0.091, 0.01), (0, math.cos(a), math.sin(a)), (-1, 0, 0), 0.18, 0.245, parent=hb)

# ---------- lit en bordel (repère monde, enfant de ALCOVE)
lump = lambda x, y: 0.07 * math.exp(-((x - 0.25)**2 + (y - 3.45)**2) / 0.08) + 0.04 * math.exp(-((x + 0.35)**2 + (y - 3.1)**2) / 0.05)
def duvet_h(x, y):
    d = max(abs(x) - 0.82, 2.86 - y, 0.0)
    return 0.645 - min(d * 2.8, 0.30) + lump(x, y) + wr(x, y, 0.02, 7, 3)
cloth('bed_duvet', M['duvet'], -0.97, 0.97, 2.72, 4.3, 44, duvet_h,
      poly=[(-0.97, 2.72), (0.97, 2.72), (0.97, 3.63), (-0.97, 4.18)], thick=0.035, parent=alcove)
# rabat replié en biais
cloth('bed_duvet_fold', M['fold'], -0.9, 0.9, 3.55, 4.1, 30,
      lambda x, y: 0.70 + lump(x, y) * 0.5 + wr(x, y, 0.018, 8, 9),
      poly=[(-0.84, 3.79), (0.84, 3.32), (0.84, 3.54), (-0.84, 4.01)], thick=0.03, parent=alcove)
# plaid caramel jeté au pied du lit, qui pend sur le côté
cloth('bed_throw', M['caramel'], 0.0, 1.05, 2.8, 3.45, 30,
      lambda x, y: 0.70 - min(max(x - 0.82, 0) * 3.0, 0.4) + wr(x, y, 0.02, 10, 5) + lump(x, y) * 0.3,
      poly=[(0.05, 2.85), (1.0, 2.95), (1.02, 3.4), (0.2, 3.42)], thick=0.015, parent=alcove)
garment('bed_hoodie', HOODIE, C['sage'], (-0.45, 3.05, 0.71), (0.05, -0.04, math.radians(115)), parent=alcove)
# "Olympe de Gouges" ouverte sur le lit (deux pages)
ob_ = bpy.data.objects.new('book_olympe_open', None); scn.collection.objects.link(ob_); ob_.parent = alcove
ob_.location = (-0.22, 3.62, 0.74); ob_.rotation_euler = (0.04, 0.03, math.radians(8))
box('olympe_open_cover', (-0.185, -0.13, -0.006), (0.185, 0.13, 0.0), C['bookred'], parent=ob_)
for side, key in ((-1, 'page_l'), (1, 'page_r')):
    a = math.radians(7) * side
    quad(key, (side * 0.088, 0, 0.012), (math.cos(a), 0, math.sin(a)), (0, 1, 0), 0.17, 0.24, parent=ob_)
# "Histoire de France au féminin", par terre
bo = bpy.data.objects.new('book_hdf', None); scn.collection.objects.link(bo); bo.parent = alcove
bo.location = (1.02, 2.66, 0.01); bo.rotation_euler = (0, 0, math.radians(-24))
box('book_hdf_body', (-0.11, -0.1375, 0), (0.11, 0.1375, 0.018), C['paper'], parent=bo)
quad('book_hdf', (0, 0, 0.0185), (1, 0, 0), (0, 1, 0), 0.22, 0.275, parent=bo)

# ---------- vêtements par terre
for i, (x, y, a) in enumerate([(0.48, 2.74, 10), (1.42, 2.44, 115)]):
    garment(f'sock{i}', SOCK, C['blush'], (x, y, 0.035), (0, 0, math.radians(a)), parent=alcove, amp=0.005, thick=0.012, n=10)
def sneaker(name, loc, rot, parent=None):   # montante toile noire, semelle et bout blancs
    sn = bpy.data.objects.new(name, None); scn.collection.objects.link(sn); sn.parent = parent
    sn.location = loc; sn.rotation_euler = rot
    CV = col('canvas_black', '#18181b', 0.85); WH = col('rubber_white', '#efece4', 0.7)
    box(name + '_sole', (-0.14, -0.048, 0), (0.14, 0.048, 0.034), WH, parent=sn, bevel=0.016, seg=4)
    box(name + '_stripe', (-0.141, -0.049, 0.012), (0.12, 0.049, 0.016), CV, parent=sn)
    box(name + '_toe', (0.07, -0.042, 0.02), (0.145, 0.042, 0.06), WH, parent=sn, bevel=0.03, seg=4)
    box(name + '_front', (-0.02, -0.043, 0.03), (0.1, 0.043, 0.075), CV, parent=sn, bevel=0.025, seg=4)
    box(name + '_shaft', (-0.135, -0.045, 0.03), (0.0, 0.045, 0.17), CV, parent=sn, bevel=0.025, seg=4)
    box(name + '_lace', (-0.03, -0.022, 0.07), (0.07, 0.022, 0.084), WH, parent=sn, bevel=0.004, seg=1)
    box(name + '_lace2', (-0.035, -0.02, 0.08), (0.0, 0.02, 0.16), WH, parent=sn, bevel=0.004, seg=1)
    cyl(name + '_patch', (-0.08, -0.047, 0.11), 0.022, 0.004, WH, seg=20, parent=sn).rotation_euler = (math.pi / 2, 0, 0)
    return sn
sneaker('sneaker_up', (0.55, 0.30, 0.0), (0, 0, math.radians(30)))                       # debout
sneaker('sneaker_down', (0.72, 0.02, 0.048), (math.radians(90), 0, math.radians(-55)))    # tombée sur le côté

# ---------- dressing (colonne d'étagères + double penderie) contre le mur gauche du coin nuit
W_ = col('dressing_white', '#f2f0ec', 0.6); DK = col('box_dark', '#3a393d', 0.9); GR = col('box_grey', '#8d8a85', 0.9)
X0, X1, Y0d, Y1d, ZT = -2.21, -1.76, 2.42, 3.97, 2.05
YS = Y0d + 0.52                                  # séparation colonne / penderie
def pb(n, a, b, m=W_): return box(n, a, b, m)
for n, y in (('dr_side0', Y0d), ('dr_side1', YS), ('dr_side2', Y1d - 0.02)):
    pb(n, (X0, y, 0), (X1, y + 0.02, ZT))
pb('dr_top', (X0, Y0d, ZT - 0.02), (X1, Y1d, ZT)); pb('dr_plinth', (X0 + 0.02, Y0d, 0), (X1, Y1d, 0.05))
pb('dr_back', (X0, Y0d, 0), (X0 + 0.01, Y1d, ZT), col('dressing_back', '#e8e4de', 0.9))
for i, z in enumerate((0.42, 0.95, 1.3, 1.66)):
    pb(f'dr_shelf{i}', (X0, Y0d + 0.02, z), (X1, YS, z + 0.02))
for i, z in enumerate((0.44, 0.69)):
    pb(f'dr_drawer{i}', (X1 - 0.02, Y0d + 0.03, z + 0.01), (X1 + 0.005, YS - 0.01, z + 0.24))
    pb(f'dr_handle{i}', (X1 + 0.004, Y0d + 0.2, z + 0.17), (X1 + 0.008, YS - 0.2, z + 0.19), DK)
# colonne : panier + chaussures, piles de vêtements, boîte, sac
cyl('dr_basket', (-1.98, Y0d + 0.27, 0.2), 0.17, 0.26, C['wicker'], seg=24)
for i, (h_, m_) in enumerate(((0.06, C['cream']), (0.05, GR), (0.06, C['denim']), (0.05, C['caramel']))):
    zb = 0.97 + sum(v for v, _ in list(((0.06, 0), (0.05, 0), (0.06, 0), (0.05, 0)))[:i])
    box(f'dr_fold{i}', (-2.12, Y0d + 0.12, zb), (-1.86, Y0d + 0.42, zb + h_), m_, bevel=0.015, seg=2)
box('dr_box1', (-2.15, Y0d + 0.08, 1.32), (-1.82, Y0d + 0.46, 1.52), col('box_white', '#f7f6f3', 0.8), bevel=0.01, seg=1)
box('dr_box2', (-2.15, Y0d + 0.05, 1.68), (-1.82, Y0d + 0.30, 1.95), DK, bevel=0.01, seg=1)
sphere('dr_bag', (-1.95, Y0d + 0.40, 1.80), 0.09, C['cream'], scale=(0.7, 0.9, 1.2))
# dessus : boîtes de rangement
for i, (y, w, h_, m_) in enumerate(((Y0d + 0.15, 0.26, 0.18, col('box_white', '#f7f6f3', 0.8)), (Y0d + 0.42, 0.2, 0.14, col('box_white', '#f7f6f3', 0.8)),
                                    (Y0d + 0.85, 0.32, 0.2, GR), (Y0d + 1.22, 0.3, 0.3, DK))):
    box(f'dr_topbox{i}', (-2.15, y - w / 2, ZT), (-1.83, y + w / 2, ZT + h_), m_, bevel=0.01, seg=1)
# double penderie : barres + vêtements sur cintres
pal = [C['black'], C['cream'], C['caramel'], C['white'], GR, C['sage'], C['blush'], C['black'], C['cream'], C['white']]
for r_, (zr, n_items, shapes) in enumerate(((1.9, 10, (TSHIRT, JACKET, DRESS)), (1.05, 9, (TSHIRT, DRESS, JACKET)))):
    rl = cyl(f'dr_rail{r_}', (0, 0, 0), 0.011, Y1d - YS - 0.04, col('rail', '#c9c9c9', 0.3, 0.8), seg=12)
    rl.rotation_euler = (math.pi / 2, 0, 0); rl.location = (-1.985, (YS + Y1d) / 2, zr)
    for i in range(n_items):
        y = YS + 0.09 + i * (Y1d - YS - 0.16) / (n_items - 1)
        poly = shapes[i % 3]; top = max(b for _, b in poly)
        a = math.radians(64 + random.uniform(-8, 8))
        garment(f'dr_cloth{r_}_{i}', poly, pal[(i * 3 + r_) % len(pal)], (-1.985, y, zr - 0.04 - top * 0.8),
                (math.pi / 2, 0, a), parent=alcove, amp=0.008, thick=0.02, n=22, scale=0.8)
        box(f'dr_hanger{r_}_{i}', (-2.1, y - 0.006, zr - 0.05), (-1.87, y + 0.006, zr - 0.035), col('hanger', '#f4f2ee', 0.6))
# chaussures sous la penderie
for i, (y, m_) in enumerate(((YS + 0.12, C['black']), (YS + 0.45, C['sneaker']), (YS + 0.8, C['caramel']))):
    for j in (0, 1):
        box(f'dr_shoe{i}_{j}', (-2.08, y + j * 0.1, 0.05), (-1.86, y + j * 0.1 + 0.08, 0.05 + (0.16 if m_ is C['black'] else 0.08)), m_, bevel=0.025, seg=3)

# ---------- trousse de maquillage ouverte au pied du miroir + mascara par terre
mk = bpy.data.objects.new('makeup', None); scn.collection.objects.link(mk); mk.parent = alcove
mk.location = (-1.90, 4.30, 0.0); mk.rotation_euler = (0, 0, math.radians(20))
POUCH = col('pouch', '#e6bfbd', 0.85); GOLD = M['gold']
box('pouch_body', (-0.12, -0.06, 0), (0.12, 0.06, 0.09), POUCH, parent=mk, bevel=0.03, seg=4)
box('pouch_inside', (-0.105, -0.045, 0.06), (0.105, 0.045, 0.091), col('pouch_in', '#4a3236', 0.9), parent=mk)
flap = box('pouch_flap', (-0.12, -0.004, 0), (0.12, 0.004, 0.09), POUCH, parent=mk, bevel=0.003, seg=1)
flap.location = (0, 0.062, 0.088); flap.rotation_euler = (math.radians(-115), 0, 0)
for i, (x, y, m_, h_) in enumerate(((-0.06, -0.01, col('lipstick', '#a8263a', 0.4), 0.06), (-0.02, 0.015, GOLD, 0.055), (0.04, -0.015, col('brush', '#3b2a22', 0.6), 0.08))):
    cyl(f'mk_item{i}', (x, y, 0.09 + h_ / 2 - 0.02), 0.011, h_, m_, seg=12, parent=mk)
box('mk_palette', (0.13, -0.09, 0), (0.24, 0.0, 0.012), col('palette', '#2b2a2e', 0.4), parent=mk, bevel=0.004, seg=1)
quad('palette', (0.185, -0.045, 0.0125), (1, 0, 0), (0, 1, 0), 0.1, 0.08, parent=mk)
cyl('mk_powder', (0.18, 0.06, 0.008), 0.035, 0.016, col('powder', '#d9b2a0', 0.3, 0.5), seg=24, parent=mk)
masc = cyl('mascara', (0, 0, 0), 0.008, 0.13, col('mascara', '#1d1d20', 0.3), seg=12)
masc.rotation_euler = (0, math.pi / 2, math.radians(35)); masc.location = (-1.66, 4.12, 0.009)
mcap = cyl('mascara_cap', (0, 0, 0), 0.0085, 0.05, col('mascara_cap', '#c9c9cf', 0.25, 0.8), seg=12)
mcap.rotation_euler = (0, math.pi / 2, math.radians(35)); mcap.location = (-1.66 + 0.075 * math.cos(math.radians(35)), 4.12 + 0.075 * math.sin(math.radians(35)), 0.009)

# ======================================================================
# ---------- 2c. Ajustements : lit décalé, prise + chargeur, déco baddie, étagère, sac, poubelle
# ======================================================================
BORD = '#6b1f2d'
BDX = 0.30   # lit + chevets décalés vers la droite (plus de place devant le miroir)
for o in list(bpy.data.objects):
    if o.parent in (alcove, None) and o.name.startswith(('bed_', 'night_', 'lamp_', 'book_olympe_open', 'alcove_rug', 'LIGHT_bed_', 'LIGHT_underbed')):
        o.location.x += BDX
# coussin carré sauge tombé du lit
fc = box('floor_cushion', (-0.15, -0.05, -0.15), (0.15, 0.05, 0.15), M['sage'], bevel=0.05, seg=4, subd=1)
fc.location = (1.36, 3.92, 0.06); fc.rotation_euler = (math.radians(84), math.radians(8), math.radians(55))
# prise murale + chargeur qui traîne par terre, près du chevet droit
box('outlet_plate', (1.92, 4.955, 0.22), (2.04, 4.97, 0.34), C['cable'], bevel=0.008, seg=2)
box('outlet_plug', (1.955, 4.93, 0.255), (2.005, 4.955, 0.305), C['cable'], bevel=0.01, seg=2)
pts = [Vector((1.98, 4.93, 0.28)), Vector((1.985, 4.86, 0.2)), Vector((1.99, 4.83, 0.012)), Vector((1.94, 4.62, 0.006)),
       Vector((2.04, 4.38, 0.006)), Vector((1.92, 4.18, 0.006)), Vector((1.82, 4.12, 0.006))]
cd2 = bpy.data.curves.new('charger_cable', 'CURVE'); cd2.dimensions = '3D'; cd2.bevel_depth = 0.0028; cd2.bevel_resolution = 2
sp2 = cd2.splines.new('NURBS'); sp2.points.add(len(pts) - 1); sp2.use_endpoint_u = True; sp2.order_u = 3
for q, v in zip(sp2.points, pts): q.co = (*v, 1)
cb2 = bpy.data.objects.new('charger_cable', cd2); cb2.data.materials.append(C['cable']); finish(cb2, shade=False)
box('charger_tip', (1.78, 4.10, 0.0), (1.83, 4.125, 0.012), C['cable'], bevel=0.003, seg=1)

# LED du rideau supprimée ; LED du bureau raccourcie (du début du bureau jusqu'à la commode)
if 'Plane.004' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Plane.004'])
led = bpy.data.objects['Plane.003']; mw = led.matrix_world; mwi = mw.inverted()
for v in led.data.vertices:
    w = mw @ v.co; w.y = min(max(w.y, -1.45), 1.19); v.co = mwi @ w
# lampadaire : plus de lueur sur le dessus de l'abat-jour (la lumière part vers le bas)
lampo = bpy.data.objects['Cube.009']
shade_top = mat('lamp_shade_top', '#2a2629', 0.5)
lampo.data.materials.append(shade_top); si = len(lampo.data.materials) - 1
for pg in lampo.data.polygons:
    mname = lampo.data.materials[pg.material_index].name if lampo.data.materials[pg.material_index] else ''
    if mname.startswith('свет2') and (lampo.matrix_world.to_3x3() @ pg.normal).z > 0.2:
        pg.material_index = si

# panneau de plantes -> cadres + vinyles (mur gauche, au-dessus de la commode)
if 'Cube.022' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Cube.022'])
FR_B = col('frame_black', '#151416', 0.5); FR_W = col('frame_oak', '#c8a27a', 0.6)
for key, y, z, w, h, fm in (('art_burst', 1.08, 2.12, 0.32, 0.44, FR_B), ('art_kind', 1.48, 1.68, 0.22, 0.28, FR_B), ('art_star', 1.48, 2.16, 0.2, 0.2, FR_W)):
    box(key + '_frame', (-2.205, y - w / 2, z - h / 2), (-2.18, y + w / 2, z + h / 2), fm, parent=None, bevel=0.004, seg=1)
    quad(key, (-2.179, y, z), (0, 1, 0), (0, 0, 1), w - 0.04, h - 0.04, parent=None)
for i, (y, z) in enumerate(((1.86, 2.22), (1.84, 1.70))):
    vy = cyl(f'vinyl{i}', (0, 0, 0), 0.15, 0.004, col('vinyl', '#0d0d0f', 0.25), seg=48, parent=None)
    vy.rotation_euler = (0, math.pi / 2, 0); vy.location = (-2.2, y, z)
    quad(f'vinyl_label{i}', (-2.197, y, z), (0, 1, 0), (0, 0, 1), 0.1, 0.1, parent=None)

# étagère du haut : petit appareil photo, petite plante tombante, parfum
SZ = 2.345
cam_ = bpy.data.objects.new('shelf_camera', None); scn.collection.objects.link(cam_); cam_.location = (-2.09, 0.66, SZ); cam_.rotation_euler = (0, 0, math.radians(-8))
box('camera_body', (-0.035, -0.06, 0), (0.035, 0.06, 0.07), col('camera_black', '#1b1b1e', 0.5), parent=cam_, bevel=0.008, seg=2)
box('camera_top', (-0.036, -0.061, 0.05), (0.036, 0.061, 0.072), col('camera_silver', '#bfc0c4', 0.3, 0.8), parent=cam_, bevel=0.004, seg=1)
cyl('camera_lens', (0.05, 0.0, 0.032), 0.024, 0.035, col('camera_lens', '#2a2a2e', 0.2, 0.5), seg=24, parent=cam_).rotation_euler = (0, math.pi / 2, 0)
pf = bpy.data.objects.new('perfume', None); scn.collection.objects.link(pf); pf.location = (-2.09, 0.36, SZ)
box('perfume_bottle', (-0.03, -0.022, 0), (0.03, 0.022, 0.075), mat('perfume_glass', '#e8b0bf', 0.08), parent=pf, bevel=0.01, seg=3)
cyl('perfume_cap', (0, 0, 0.09), 0.014, 0.03, M['gold'], seg=16, parent=pf)
PL = (-2.1, -0.42)
cyl('mini_pot', (PL[0], PL[1], SZ + 0.04), 0.05, 0.08, col('pot_white', '#f1eee8', 0.6), seg=20, parent=None)
random.seed(5)
for k in range(5):
    sx = PL[1] + random.uniform(-0.04, 0.04); drop = random.uniform(0.35, 0.7)
    vpts = [Vector((PL[0] + 0.02, sx, SZ + 0.08)), Vector((-1.96, sx + random.uniform(-0.03, 0.03), SZ + 0.03))]
    for t in range(1, 6):
        vpts.append(Vector((-1.95 + 0.01 * math.sin(t + k), sx + 0.03 * math.sin(t * 1.3 + k), SZ - drop * t / 5)))
    cdv = bpy.data.curves.new(f'vine{k}', 'CURVE'); cdv.dimensions = '3D'; cdv.bevel_depth = 0.0025
    spv = cdv.splines.new('NURBS'); spv.points.add(len(vpts) - 1); spv.use_endpoint_u = True; spv.order_u = 3
    for q, v in zip(spv.points, vpts): q.co = (*v, 1)
    vo = bpy.data.objects.new(f'vine{k}', cdv); vo.data.materials.append(M['leaf']); finish(vo, parent=None, shade=False)
    for t in range(2, 7):
        v = vpts[t]
        lf = sphere(f'vine_leaf{k}_{t}', (0, 0, 0), 0.022, M['leaf2'] if (t + k) % 2 else M['leaf'], scale=(0.4, 1.0, 0.75), parent=None)
        lf.location = (v.x + 0.012, v.y + (0.015 if t % 2 else -0.015), v.z); lf.rotation_euler = (random.uniform(-0.5, 0.5), 0, random.uniform(0, 3))

# tote bag en cuir noir adossé au fauteuil, cahiers et feuilles qui dépassent
tb = bpy.data.objects.new('tote_bag', None); scn.collection.objects.link(tb); tb.location = (-0.05, 1.50, 0.535); tb.rotation_euler = (0, math.radians(90), math.radians(-30))   # couché sur le pouf, ouverture vers la pièce
LEA = col('leather_black', '#1a181a', 0.42)
box('tote_body', (-0.06, -0.19, 0), (0.06, 0.19, 0.33), LEA, parent=tb, bevel=0.02, seg=3)
for j, (y0_, m_) in enumerate(((-0.12, C['paper']), (-0.02, C['kraft']), (0.06, col('notebook_bord', BORD, 0.8)), (0.11, C['paper']))):
    sh_ = box(f'tote_paper{j}', (-0.02, y0_, 0.2), (0.02, y0_ + (0.14 if j != 0 else 0.15), 0.40 - j * 0.015), m_, parent=tb, bevel=0.002, seg=1)
    sh_.rotation_euler = (math.radians(-6 + 5 * j), 0, 0)
for j, x_ in enumerate((-0.05, 0.05)):
    hp = [Vector((x_, -0.13, 0.315)), Vector((x_, -0.1, 0.43)), Vector((x_, 0.1, 0.43)), Vector((x_, 0.13, 0.315))]
    cdh = bpy.data.curves.new(f'tote_handle{j}', 'CURVE'); cdh.dimensions = '3D'; cdh.bevel_depth = 0.01
    sph = cdh.splines.new('NURBS'); sph.points.add(3); sph.use_endpoint_u = True; sph.order_u = 3
    for q, v in zip(sph.points, hp): q.co = (*v, 1)
    ho = bpy.data.objects.new(f'tote_handle{j}', cdh); ho.data.materials.append(LEA); finish(ho, parent=tb, shade=False)

# meuble d'appoint à gauche du bureau supprimé (la poubelle prend sa place)
if 'Cylinder.003' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Cylinder.003'])
o3 = bpy.data.objects['node_0.003']; bm = bmesh.new(); bm.from_mesh(o3.data); mw3 = o3.matrix_world
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (lambda w: w.x < -1.75 and w.y < -1.7 and w.z < 0.9)(mw3 @ v.co)], context='VERTS')
bm.to_mesh(o3.data); bm.free()
# poubelle à gauche du bureau (+ papier froissé dedans)
cyl('bin', (-1.80, -1.83, 0.15), 0.12, 0.30, col('bin_black', '#1d1c1f', 0.5, 0.3), seg=32, parent=None)
cyl('bin_in', (-1.80, -1.83, 0.30), 0.112, 0.004, col('bin_inside', '#0e0e10', 0.9), seg=32, parent=None)
sphere('bin_paper', (-1.76, -1.86, 0.29), 0.04, C['paper'], parent=None)

# ---------- 3. Rideau en deux moitiés ----------
cur = bpy.data.objects['node_0']
bpy.context.view_layer.objects.active = cur
for o in bpy.context.selected_objects: o.select_set(False)
cur.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(cur.data)
geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0))
bm.to_mesh(cur.data); bm.free()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for p in cur.data.polygons: p.select = p.center.x > 0
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
right = [o for o in bpy.context.selected_objects if o != cur][0]
cur.name, right.name = 'curtain_L', 'curtain_R'
for o in (cur, right):
    for s_ in bpy.context.selected_objects: s_.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception as e: print('normals', e)
    for p_ in o.data.polygons: p_.use_smooth = True
for o, x in ((cur, -2.24), (right, 2.24)):
    scn.cursor.location = (x, 2.1, 0)
    for s_ in bpy.context.selected_objects: s_.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

# ---------- casque du bureau : objet séparé (élément du parcours « Le patriarcat »)
hsrc = bpy.data.objects['node_0.002']
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = hsrc; hsrc.select_set(True)
bm = bmesh.new(); bm.from_mesh(hsrc.data); bm.verts.ensure_lookup_table()
mw = hsrc.matrix_world; seen = set(); best = None
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; comp = []; seen.add(v.index)
    while st:
        x = st.pop(); comp.append(x.index)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    ws = [mw @ bm.verts[i].co for i in comp]
    cx = sum(w.x for w in ws) / len(ws); cy = sum(w.y for w in ws) / len(ws)
    if -1.92 < cx < -1.70 and 0.30 < cy < 0.72 and len(comp) > 150 and (best is None or len(comp) > len(best)): best = comp
bm.free()
sel = set(best)
for v in hsrc.data.vertices: v.select = v.index in sel
for pg in hsrc.data.polygons: pg.select = all(i in sel for i in pg.vertices)
for ed in hsrc.data.edges: ed.select = all(i in sel for i in ed.vertices)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
hp = [o for o in bpy.context.selected_objects if o != hsrc][0]; hp.name = 'headphones'
for o in bpy.context.selected_objects: o.select_set(False)
hp.select_set(True); bpy.context.view_layer.objects.active = hp
# le petit gadget au cœur fait partie du même morceau : on le rend au bureau
mwh = hp.matrix_world
hiw = [mwh @ v.co for v in hp.data.vertices if (mwh @ v.co).z > 1.10]          # seul le gadget dépasse 1,10 m
gcx = sum(w.x for w in hiw) / len(hiw); gcy = sum(w.y for w in hiw) / len(hiw)
print('GADGET_CENTER', round(gcx, 3), round(gcy, 3), len(hiw))
for v in hp.data.vertices:
    w = mwh @ v.co; v.select = (w.x - gcx) ** 2 + (w.y - gcy) ** 2 < 0.115 ** 2
print('PRESEL', sum(v.select for v in hp.data.vertices))
for pg in hp.data.polygons: pg.select = all(hp.data.vertices[i].select for i in pg.vertices)
for ed in hp.data.edges: ed.select = all(hp.data.vertices[i].select for i in ed.vertices)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
gad = [o for o in bpy.context.selected_objects if o != hp]
print('SPLIT', sum(v.select for v in hp.data.vertices), len(hp.data.vertices), [o.name for o in bpy.context.selected_objects], bpy.context.view_layer.objects.active.name)
if gad: gad[0].name = 'heart_gadget'
for o in bpy.context.selected_objects: o.select_set(False)
hp.select_set(True); bpy.context.view_layer.objects.active = hp
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
print('HEADPHONES', len(best), [round(c, 2) for c in hp.location])

# ---------- 4. Repères lumières pièce principale ----------
empty('LIGHT_floor', (1.31, 1.18, 1.62))
empty('LIGHT_desk', (-1.66, -0.15, 1.12))
empty('LIGHT_shelf', (-1.95, -0.1, 2.25))

bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', export_lights=False, export_apply=True, export_extras=False)
print('EXPORTED', OUT_GLB)
