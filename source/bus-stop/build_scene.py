"""Night Bus Stop: a stylized low-poly forest bus stop at night.

Run headless to rebuild the scene and render the portfolio shots:
    /Applications/Blender.app/Contents/MacOS/Blender -b --python build_scene.py -- <output_dir>
The .blend is saved next to this script so it can be opened and edited.

Art direction: a lived-in stop on the last route out of town. Nothing is
perfectly straight or clean. Poles lean, the ground is uneven, paint is
patchy, flyers are taped to the glass, and a cat has claimed the bench.
"""
import bpy, math, os, random, sys
from mathutils import Vector, noise

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(__file__)
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)
J = lambda a: random.uniform(-a, a)                 # small hand-placed jitter
deg = math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def hex_rgba(h, a=1.0):
    h = h.lstrip('#')
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


# ---------------------------------------------------------------------------
# Materials: every surface gets painterly color and roughness variation
# ---------------------------------------------------------------------------
def mat(name, color, rough=0.8, emit=None, strength=0.0, alpha=1.0, metal=0.0,
        vary=None, scale=4.0, grain=False):
    """vary: second color blended in by noise, so surfaces look painted, not flat."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    p = n.get('Principled BSDF')
    p.inputs['Base Color'].default_value = hex_rgba(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if vary:
        tc = n.new('ShaderNodeTexCoord')
        if grain:   # stretched wave bands read as wood grain
            tex = n.new('ShaderNodeTexWave'); tex.inputs['Scale'].default_value = scale
            tex.inputs['Distortion'].default_value = 6; tex.inputs['Detail'].default_value = 3
        else:
            tex = n.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = scale
            tex.inputs['Detail'].default_value = 4; tex.inputs['Roughness'].default_value = 0.65
        l.new(tc.outputs['Object'], tex.inputs['Vector'])
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = hex_rgba(color)
        ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = hex_rgba(vary)
        l.new(tex.outputs['Fac'], ramp.inputs['Fac']); l.new(ramp.outputs['Color'], p.inputs['Base Color'])
        rr = n.new('ShaderNodeMapRange')
        rr.inputs['To Min'].default_value = max(0.02, rough - 0.25); rr.inputs['To Max'].default_value = min(1, rough + 0.1)
        l.new(tex.outputs['Fac'], rr.inputs['Value']); l.new(rr.outputs['Result'], p.inputs['Roughness'])
    if emit:
        p.inputs['Emission Color'].default_value = hex_rgba(emit)
        p.inputs['Emission Strength'].default_value = strength
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
        for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
            try: setattr(m, attr, val)
            except Exception: pass
    return m


M = {
    'ground': mat('Ground', '#1e3230', 1.0, vary='#2b3d2a', scale=0.6),
    'road': mat('Asphalt', '#24252e', 0.85, vary='#30303a', scale=1.5),
    'patch': mat('Asphalt Patch', '#1a1b22', 0.9),
    'line': mat('Road Line', '#d8c27a', 0.7, vary='#8f8460', scale=9),
    'curb': mat('Curb', '#5d5d6a', 0.9, vary='#474754', scale=6),
    'walk': mat('Sidewalk', '#3e3f4a', 0.95, vary='#34343e', scale=3),
    'puddle': mat('Puddle', '#0d1020', 0.03),
    'metal': mat('Painted Metal', '#2d3a4a', 0.5, metal=0.4, vary='#4a3a30', scale=7),
    'rust': mat('Rusty Metal', '#5a3a2a', 0.8, vary='#2d3a4a', scale=5),
    'roof': mat('Shelter Roof', '#8a3a2e', 0.6, vary='#6e2f27', scale=5),
    'glass': mat('Glass', '#1a2433', 0.05, alpha=0.28),
    'wood': mat('Bench Wood', '#8a5a3a', 0.7, vary='#a8724a', scale=3, grain=True),
    'sign': mat('Sign', '#2f6fae', 0.5, '#2f6fae', 0.4),
    'white': mat('Sign White', '#f4f1ff', 0.5, '#f4f1ff', 0.6),
    'board': mat('Timetable Board', '#e9e4d2', 0.6, '#e9e4d2', 0.35),
    'flyer_y': mat('Flyer Yellow', '#e8c95a', 0.7, '#e8c95a', 0.2),
    'flyer_p': mat('Flyer Pink', '#e89aa8', 0.7, '#e89aa8', 0.2),
    'flyer_b': mat('Flyer Blue', '#9ec7e0', 0.7, '#9ec7e0', 0.2),
    'tape': mat('Tape', '#efe2b8', 0.6),
    'lamp': mat('Lamp Glow', '#ffcf8a', 0.4, '#ffb45a', 14.0),
    'lantern': mat('Paper Lantern', '#e8865a', 0.6, '#ff9a50', 9.0),
    'trunk': mat('Bark', '#3a2a22', 1.0, vary='#4a3828', scale=8),
    'rock': mat('Rock', '#4a4a58', 0.95, vary='#3a4038', scale=4),
    'grass': mat('Grass', '#3f6e45', 0.9, vary='#6b7a3a', scale=2),
    'leaf_o': mat('Leaf Orange', '#c8643a', 0.8),
    'leaf_y': mat('Leaf Yellow', '#d6a23e', 0.8),
    'leaf_r': mat('Leaf Red', '#9a3a2e', 0.8),
    'fly': mat('Firefly', '#ffd84a', 0.5, '#ffd84a', 12.0),
    'moth': mat('Moth', '#e8dcc0', 0.8, '#ffe8b0', 0.6),
    'moon': mat('Moon', '#f4ecc8', 0.5, '#f4ecc8', 3.0),
    'bag': mat('Backpack', '#5a6e3a', 0.8, vary='#4a5c30', scale=6),
    'strap': mat('Strap', '#2e3a22', 0.8),
    'cat': mat('Cat Fur', '#c87a3e', 0.9, vary='#e8a46a', scale=10),
    'cat_dark': mat('Cat Stripes', '#7a4422', 0.9),
    'eye': mat('Cat Eye', '#9ae07a', 0.3, '#9ae07a', 3.0),
    'bin': mat('Bin', '#3c5a4a', 0.6, vary='#2c4238', scale=6),
    'cup': mat('Paper Cup', '#e9e4d2', 0.7),
    'wire': mat('Wire', '#101018', 0.6),
    'pole': mat('Wood Pole', '#4a3a2e', 0.95, vary='#5e4a3a', scale=2, grain=True),
}
PINES = [mat(f'Pine {i}', c, 0.9, vary=v, scale=3) for i, (c, v) in enumerate(
    (('#2f6a55', '#3c7a5c'), ('#25574a', '#2f6a55'), ('#2c5f58', '#3a6e64'), ('#33624a', '#4a7650'), ('#234e46', '#2c5f58')))]
AUTUMN = [mat('Pine Autumn', '#a8643a', 0.9, vary='#c8823e', scale=3), mat('Pine Gold', '#9a8a3a', 0.9, vary='#b8a04a', scale=3)]


def add(prim, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), material=None, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + prim + '_add')(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    if material: o.data.materials.append(material)
    return o


def bevel(o, w=0.02, seg=2):
    b = o.modifiers.new('Bevel', 'BEVEL'); b.width = w; b.segments = seg
    return o


def flat(o):
    for p in o.data.polygons: p.use_smooth = False


def clone(o, loc, rot=(0, 0, 0), scale=None):
    """Linked duplicate: shares the mesh, so hundreds of tufts or leaves stay cheap."""
    c = o.copy(); c.location = loc; c.rotation_euler = rot
    if scale: c.scale = scale
    for col in o.users_collection: col.objects.link(c)
    return c


def curve(name, pts, depth, material):
    cd = bpy.data.curves.new(name, 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = depth; cd.bevel_resolution = 2
    sp = cd.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cd); o.data.materials.append(material)
    scene.collection.objects.link(o)
    return o


def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


def move_to(objs, col):
    for o in objs:
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)

# ---------------------------------------------------------------------------
# Ground: flat under the road, rolling and lumpy away from it
# ---------------------------------------------------------------------------
env = []
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=80)
ground = bpy.context.active_object; ground.name = 'Ground'; ground.data.materials.append(M['ground'])
for v in ground.data.vertices:
    x, y = v.co.x, v.co.y
    away = max(0.0, (x - 6.3) if x > 0 else (-3.6 - x))           # distance from road and sidewalk
    lift = min(1.0, away / 3.0)
    v.co.z = lift * (noise.noise(Vector((x * 0.18, y * 0.18, 0))) * 0.9 + noise.noise(Vector((x * 0.9, y * 0.9, 3))) * 0.12) - 0.02
env.append(ground)

env.append(add('plane', 'Road', (0, 0, 0.01), (3, 40, 1), material=M['road']))
for y in range(-38, 40, 4):
    if random.random() < 0.12: continue                            # a few dashes worn away
    d = add('plane', 'Road Line', (J(0.03), y + J(0.15), 0.02), (0.08, 0.9 * random.uniform(0.75, 1), 1), (0, 0, deg(J(1.5))), material=M['line'])
    env.append(d)
for x, y, sx, sy in ((-1.2, -3.5, 0.9, 0.6), (1.6, 5.2, 0.6, 1.1), (-0.6, 11, 1.1, 0.5)):
    env.append(add('plane', 'Asphalt Patch', (x, y, 0.015), (sx, sy, 1), (0, 0, deg(J(20))), material=M['patch']))
env.append(bevel(add('cube', 'Curb', (3.15, 0, 0.08), (0.15, 40, 0.08), material=M['curb']), 0.03))
env.append(add('cube', 'Sidewalk', (4.6, 0, 0.06), (1.3, 40, 0.06), material=M['walk']))
# puddles catch the lamp light
for x, y, s in ((2.2, -1.4, 0.7), (-1.6, -6.5, 1.1), (4.0, 2.1, 0.5), (1.1, 3.8, 0.45)):
    pz = 0.125 if x > 3.3 else 0.021
    pd = add('cylinder', 'Puddle', (x, y, pz), (s, s * random.uniform(0.5, 0.8), 0.002), (0, 0, deg(random.uniform(0, 180))), material=M['puddle'], vertices=14)
    env.append(pd)

# ---------------------------------------------------------------------------
# Bus shelter, slightly crooked and well used
# ---------------------------------------------------------------------------
shelter = []
SX, SY = 5.0, 0.0
for dx in (-0.85, 0.85):
    for dy in (-1.6, 1.6):
        shelter.append(add('cube', 'Post', (SX + dx, SY + dy, 1.25), (0.05, 0.05, 1.2), (deg(J(1.2)), deg(J(1.2)), 0), material=M['metal']))
shelter.append(bevel(add('cube', 'Roof', (SX + 0.05, SY, 2.5), (1.15, 1.85, 0.06), (deg(1.5), deg(-6), 0), material=M['roof']), 0.03))
shelter.append(add('cube', 'Back Glass', (SX + 0.85, SY, 1.3), (0.02, 1.55, 0.95), material=M['glass']))
shelter.append(add('cube', 'Side Glass', (SX + 0.0, SY + 1.6, 1.3), (0.8, 0.02, 0.95), material=M['glass']))
# flyers and a timetable taped to the back glass, none of them quite level
for y, z, w, h, m in ((-0.95, 1.55, 0.16, 0.22, 'flyer_y'), (-0.7, 1.35, 0.13, 0.17, 'flyer_p'), (0.95, 1.65, 0.15, 0.2, 'flyer_b'), (-1.15, 1.1, 0.1, 0.14, 'flyer_p')):
    f = add('cube', 'Flyer', (SX + 0.82, SY + y, z), (0.003, w, h), (deg(J(6)), 0, 0), material=M[m]); shelter.append(f)
    shelter.append(add('cube', 'Tape', (SX + 0.815, SY + y + J(0.04), z + h), (0.003, 0.05, 0.015), (deg(J(15)), 0, 0), material=M['tape']))
shelter.append(add('cube', 'Timetable Frame', (SX + 0.82, SY + 0.25, 1.45), (0.01, 0.32, 0.4), material=M['metal']))
shelter.append(add('cube', 'Timetable', (SX + 0.81, SY + 0.25, 1.45), (0.006, 0.28, 0.36), material=M['board']))
for i in range(6):
    shelter.append(add('cube', 'Timetable Row', (SX + 0.805, SY + 0.25 + J(0.01), 1.7 - i * 0.09), (0.003, 0.22 * random.uniform(0.6, 1), 0.012), material=M['metal']))
# bench with uneven slats
for i, z in enumerate((0.48, 0.56)):
    shelter.append(bevel(add('cube', 'Bench Slat', (SX + 0.45 + i * 0.12, SY + J(0.02), z + J(0.006)), (0.06, 1.2, 0.025), (deg(J(0.8)), 0, deg(J(0.8))), material=M['wood']), 0.008))
for i in range(3):
    shelter.append(bevel(add('cube', 'Bench Back Slat', (SX + 0.72, SY + J(0.02), 0.75 + i * 0.13), (0.02, 1.2, 0.04), (0, deg(J(1)), deg(J(0.6))), material=M['wood']), 0.008))
for dy in (-1.0, 1.0):
    shelter.append(add('cube', 'Bench Leg', (SX + 0.5, SY + dy, 0.24), (0.04, 0.04, 0.24), material=M['metal']))
# backpack, slumped a little
BX, BY = SX + 0.52, SY - 0.35
for name, loc, sc, m in (('Backpack', (BX, BY, 0.78), (0.13, 0.19, 0.21), 'bag'),
                         ('Backpack Pocket', (BX - 0.13, BY, 0.7), (0.04, 0.14, 0.1), 'bag'),
                         ('Backpack Flap', (BX - 0.03, BY, 0.97), (0.13, 0.18, 0.04), 'strap'),
                         ('Strap', (BX + 0.12, BY - 0.09, 0.8), (0.025, 0.025, 0.2), 'strap'),
                         ('Strap', (BX + 0.12, BY + 0.09, 0.8), (0.025, 0.025, 0.2), 'strap')):
    o = bevel(add('cube', name, loc, sc, (deg(-4), deg(-7), deg(12)), material=M[m]), min(sc) * 0.6, 3)
    shelter.append(o)

# a cat curled up asleep on the bench
CX, CY, CZ = SX + 0.42, SY + 0.55, 0.62
cat = []
cat.append(add('uv_sphere', 'Cat Body', (CX, CY, CZ + 0.06), (0.17, 0.11, 0.08), (0, 0, deg(18)), material=M['cat'], segments=16, ring_count=10))
cat.append(add('uv_sphere', 'Cat Head', (CX - 0.07, CY - 0.13, CZ + 0.08), (0.075, 0.07, 0.06), (0, deg(-8), deg(30)), material=M['cat'], segments=14, ring_count=8))
for side in (-1, 1):
    ear = add('cone', 'Cat Ear', (CX - 0.07 + side * 0.035, CY - 0.155, CZ + 0.13), (0.022, 0.018, 0.035), (deg(15), deg(side * 18), 0), material=M['cat'], vertices=4)
    cat.append(ear)
for i in range(3):   # stripes
    cat.append(add('uv_sphere', 'Cat Stripe', (CX + 0.02 + i * 0.05, CY + 0.01 - i * 0.01, CZ + 0.125), (0.012, 0.09, 0.012), (0, 0, deg(18)), material=M['cat_dark'], segments=8, ring_count=4))
tail = curve('Cat Tail', [(CX + 0.15, CY + 0.06, CZ + 0.04), (CX + 0.12, CY + 0.17, CZ + 0.03), (CX - 0.02, CY + 0.15, CZ + 0.03), (CX - 0.12, CY + 0.05, CZ + 0.035)], 0.022, M['cat'])
cat.append(tail)
for side in (-1, 1):   # sleepy, half-open eyes catch the lamp
    cat.append(add('uv_sphere', 'Cat Eye', (CX - 0.135, CY - 0.155 + side * 0.028, CZ + 0.095), (0.004, 0.012, 0.004), material=M['eye'], segments=8, ring_count=4))
for o in cat:   # soft fur: smooth shading, then scale the whole cat up a touch around its center
    if o.type == 'MESH':
        for poly in o.data.polygons: poly.use_smooth = True
cat_root = bpy.data.objects.new('Cat', None); cat_root.location = (CX, CY, CZ); scene.collection.objects.link(cat_root)
bpy.context.view_layer.update()   # make cat_root.matrix_world valid before parenting
for o in cat:
    o.parent = cat_root; o.matrix_parent_inverse = cat_root.matrix_world.inverted()
cat_root.scale = (1.35, 1.35, 1.35)
shelter += cat + [cat_root]

# hanging paper lantern under the roof
shelter.append(add('cylinder', 'Lantern Cord', (SX - 0.3, SY - 0.5, 2.2), (0.006, 0.006, 0.25), material=M['metal'], vertices=6))
shelter.append(add('uv_sphere', 'Paper Lantern', (SX - 0.3, SY - 0.5, 1.85), (0.16, 0.16, 0.2), (0, deg(6), 0), material=M['lantern'], segments=10, ring_count=6))

# bus stop sign, leaning after years of wind
shelter.append(add('cylinder', 'Sign Pole', (3.7, -2.6, 1.3), (0.04, 0.04, 1.3), (deg(3), deg(-2.5), 0), material=M['rust'], vertices=8))
shelter.append(add('cylinder', 'Sign', (3.64, -2.67, 2.54), (0.32, 0.32, 0.03), (deg(90), deg(4), deg(87)), material=M['sign'], vertices=24))
shelter.append(add('cube', 'Sign Bus Icon', (3.605, -2.67, 2.54), (0.01, 0.17, 0.1), (deg(4), 0, deg(-3)), material=M['white']))

# litter bin and a paper cup someone missed
shelter.append(bevel(add('cylinder', 'Bin', (4.0, 1.95, 0.42), (0.22, 0.22, 0.36), material=M['bin'], vertices=12), 0.02))
shelter.append(add('torus', 'Bin Rim', (4.0, 1.95, 0.79), (0.22, 0.22, 0.6), material=M['metal'], major_segments=16, minor_segments=6, minor_radius=0.03))
shelter.append(add('cone', 'Paper Cup', (4.35, 2.35, 0.17), (0.04, 0.04, 0.05), (deg(90), 0, deg(40)), material=M['cup'], vertices=10, radius1=0.7, radius2=1.0))

# street lamp with a lantern head and moths
lamp = []
LX, LY = 3.6, 3.2
lamp.append(add('cylinder', 'Lamp Pole', (LX, LY, 1.7), (0.06, 0.06, 1.7), (deg(-1.2), deg(1.5), 0), material=M['metal'], vertices=8))
lamp.append(add('cube', 'Lamp Arm', (LX - 0.33, LY, 3.36), (0.35, 0.03, 0.03), (0, deg(2), 0), material=M['metal']))
lamp.append(bevel(add('cube', 'Lantern Cap', (LX - 0.68, LY, 3.18), (0.16, 0.16, 0.04), material=M['metal']), 0.02))
lamp.append(add('cube', 'Lantern Glow', (LX - 0.68, LY, 2.98), (0.11, 0.11, 0.17), material=M['lamp']))
moth = add('plane', 'Moth', (0, 0, 0), (0.025, 0.018, 1), material=M['moth'])
for i in range(9):
    a = i / 9 * 6.28 + J(0.4)
    lamp.append(clone(moth, (LX - 0.68 + math.cos(a) * random.uniform(0.25, 0.5), LY + math.sin(a) * random.uniform(0.25, 0.5), 2.95 + J(0.3)),
                      (deg(J(60)), deg(J(60)), random.uniform(0, 6.28))))
moth.location = (LX - 0.4, LY + 0.2, 3.05); lamp.append(moth)

# power lines along the far side of the road
wires = []
for py in (-16, 6, 28):
    wires.append(add('cylinder', 'Power Pole', (-4.7, py, 4.0), (0.11, 0.11, 4.0), (deg(J(2)), deg(J(2)), 0), material=M['pole'], vertices=8))
    wires.append(add('cube', 'Cross Arm', (-4.7, py, 7.5), (0.9, 0.06, 0.06), (0, deg(J(3)), 0), material=M['pole']))
for wx in (-5.4, -4.7, -4.0):
    for a, b in ((-40, -16), (-16, 6), (6, 28), (28, 50)):
        pts = []
        for i in range(13):
            tt = i / 12
            pts.append((wx, a + (b - a) * tt, 7.6 - 0.9 * math.sin(math.pi * tt)))
        wires.append(curve('Wire', pts, 0.012, M['wire']))

# ---------------------------------------------------------------------------
# Lights
# ---------------------------------------------------------------------------
def light(kind, name, loc, energy, color, size=0.3, rot=(0, 0, 0)):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = hex_rgba(color)[:3]
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = size
    if kind == 'AREA': d.size = size
    o = bpy.data.objects.new(name, d)
    o.location = loc; o.rotation_euler = rot
    scene.collection.objects.link(o)
    return o

lights = [
    light('POINT', 'Lamp Light', (LX - 0.68, LY, 2.85), 900, '#ffb066', 0.15),
    light('AREA', 'Shelter Light', (SX, SY, 2.4), 130, '#ffd89a', 1.4),
    light('POINT', 'Lantern Light', (SX - 0.3, SY - 0.5, 1.8), 140, '#ff9a50', 0.12),
    light('SUN', 'Moonlight', (0, 0, 10), 1.1, '#8a9ce8', rot=(deg(50), deg(-20), deg(-60))),
    light('POINT', 'Far Window', (-14, 22, 1.6), 60, '#ffb066', 0.3),
]

# ---------------------------------------------------------------------------
# Forest: irregular pines, a few turning color, grass tufts and leaves
# ---------------------------------------------------------------------------
forest = []
def ground_z(x, y):
    away = max(0.0, (x - 6.3) if x > 0 else (-3.6 - x)); lift = min(1.0, away / 3.0)
    return lift * (noise.noise(Vector((x * 0.18, y * 0.18, 0))) * 0.9 + noise.noise(Vector((x * 0.9, y * 0.9, 3))) * 0.12) - 0.02

def pine(x, y, s):
    z0 = ground_z(x, y)
    lean = (deg(J(4)), deg(J(4)), 0)
    trunk = add('cylinder', 'Trunk', (x, y, z0 + 0.5 * s), (0.12 * s, 0.12 * s, 0.5 * s), lean, material=M['trunk'], vertices=6)
    parts = [trunk]
    m = random.choice(AUTUMN) if random.random() < 0.12 else random.choice(PINES)
    tiers = random.choice((3, 3, 4))
    for i in range(tiers):
        r = (1.0 - i * 0.22) * random.uniform(0.85, 1.1)
        z = 1.2 + i * 0.72
        c = add('cone', 'Pine Tier', (x + J(0.08) * s, y + J(0.08) * s, z0 + z * s), (r * s, r * s * random.uniform(0.85, 1.1), (1.4 - i * 0.18) * s * 0.5),
                (lean[0] + deg(J(3)), lean[1] + deg(J(3)), random.random() * 6), material=m, vertices=random.choice((6, 7, 8)))
        flat(c); parts.append(c)
    return parts

spots = []
for _ in range(500):
    x, y = random.uniform(-30, 30), random.uniform(-30, 30)
    if -5.0 < x < 7.6 and -9 < y < 9: continue
    if -5.0 < x < 4.5: continue
    if any((x - a) ** 2 + (y - b) ** 2 < 4.0 for a, b in spots): continue
    spots.append((x, y))
    if len(spots) > 130: break
for x, y in spots:
    forest += pine(x, y, random.uniform(1.0, 2.2))
for x, y, s in ((8.6, -2.5, 1.9), (9.2, 1.8, 2.3), (7.9, 4.6, 1.5), (8.4, -6.0, 2.0), (-6.4, 6.5, 2.2), (-6.0, -4.0, 1.7)):
    forest += pine(x, y, s)
for _ in range(18):
    x, y = random.uniform(5.9, 9.5), random.uniform(-9, 9)
    r = add('ico_sphere', 'Rock', (x, y, ground_z(x, y) + 0.03), (random.uniform(.12, .4),) * 3, (J(1), J(1), J(3)), material=M['rock'], subdivisions=1)
    r.scale.z *= 0.6; flat(r); forest.append(r)

# grass tufts: three thin blades, cloned along the verges and against the shelter
blades = []
for i in range(3):
    b = add('cone', 'Grass Blade', (J(0.03), J(0.03), 0.09), (0.018, 0.018, 0.1), (deg(J(18)), deg(J(18)), 0), material=M['grass'], vertices=3)
    blades.append(b)
bpy.ops.object.select_all(action='DESELECT')
for b in blades: b.select_set(True)
bpy.context.view_layer.objects.active = blades[0]; bpy.ops.object.join()
tuft = bpy.context.active_object; tuft.name = 'Grass Tuft'
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)   # so clone scales multiply, not replace
tuft.location = (5.95, -3, ground_z(5.95, -3))
forest.append(tuft)
for _ in range(260):
    side = random.random()
    if side < 0.55: x = random.uniform(5.95, 9.5)
    elif side < 0.8: x = random.uniform(-9, -3.7)
    else: x = random.choice((5.85, 4.25)) + J(0.1)          # cracks along the sidewalk and shelter base
    y = random.uniform(-12, 12)
    sc = random.uniform(0.7, 1.8)
    forest.append(clone(tuft, (x, y, max(ground_z(x, y), 0.11 if 3.3 < x < 5.9 else -1)), (0, 0, random.uniform(0, 6.28)), (sc, sc, sc * random.uniform(0.8, 1.4))))

leaf_meshes = [add('plane', 'Leaf', (0, 0, -5), (0.045, 0.028, 1), material=M[k]) for k in ('leaf_o', 'leaf_y', 'leaf_r')]
for _ in range(170):
    x = random.uniform(2.4, 6.2) if random.random() < 0.75 else random.uniform(-3, 2.4)
    y = random.uniform(-7, 7) + (J(1.5) if x > 4 else 0)
    z = 0.125 if 3.3 < x < 5.9 else (0.026 if x < 3.3 else max(ground_z(x, y), 0.01) + 0.01)
    forest.append(clone(random.choice(leaf_meshes), (x, y, z), (deg(J(12)), deg(J(12)), random.uniform(0, 6.28))))
for lm in leaf_meshes: forest.append(lm)

fx = []
for _ in range(40):
    # fireflies cluster near the warm lights and the treeline, not evenly everywhere
    cx, cy = random.choice(((LX, LY), (SX + 1.2, SY), (7.5, -4), (7.8, 4)))
    fx.append(add('ico_sphere', 'Firefly', (cx + J(2.2), cy + J(2.5), random.uniform(0.3, 2.4)), (0.022,) * 3, material=M['fly'], subdivisions=1))
# keep fireflies out of the close-up's line of sight to the cat
_cam, _cat = Vector((3.75, -0.75, 0.92)), Vector((CX, CY, CZ + 0.1))
for f in [f for f in fx if f.name.startswith('Firefly')]:
    v = f.location - _cam; d = _cat - _cam; t_ = max(0, min(1, v.dot(d) / d.length_squared))
    if (v - d * t_).length < 0.45: bpy.data.objects.remove(f); fx.remove(f)
fx.append(add('uv_sphere', 'Moon', (34, 78, 30), (2.4,) * 3, material=M['moon']))

fog = add('cube', 'Fog Volume', (2, 0, 6), (30, 30, 6))
fm = bpy.data.materials.new('Fog'); fm.use_nodes = True
nt = fm.node_tree; nt.nodes.clear()
vol = nt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = 0.022
vol.inputs['Color'].default_value = hex_rgba('#a8a4e0')
out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(vol.outputs[0], out.inputs['Volume'])
fog.data.materials.append(fm)

move_to(env, collection('Environment'))
move_to(shelter, collection('Bus Shelter'))
move_to(lamp, collection('Street Lamp'))
move_to(wires, collection('Power Lines'))
move_to(forest, collection('Forest'))
move_to(fx + [fog], collection('Atmosphere'))
move_to(lights, collection('Lights'))

# ---------------------------------------------------------------------------
# World: night sky with uneven stars and a purple glow near the horizon
# ---------------------------------------------------------------------------
world = bpy.data.worlds.new('Night'); scene.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; wn.clear()
tc = wn.new('ShaderNodeTexCoord'); vor = wn.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 260
ramp = wn.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
ramp.color_ramp.elements[1].position = 0.035; ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
grad = wn.new('ShaderNodeSeparateXYZ'); sky = wn.new('ShaderNodeValToRGB')
sky.color_ramp.elements[0].color = hex_rgba('#4a3a78')
sky.color_ramp.elements.new(0.12).color = hex_rgba('#2a3470')
sky.color_ramp.elements[2].position = 0.5; sky.color_ramp.elements[2].color = hex_rgba('#070820')
mix = wn.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'ADD'
bgn = wn.new('ShaderNodeBackground'); bgn.inputs['Strength'].default_value = 1.0
wout = wn.new('ShaderNodeOutputWorld')
wl.new(tc.outputs['Generated'], vor.inputs['Vector']); wl.new(vor.outputs['Distance'], ramp.inputs['Fac'])
wl.new(tc.outputs['Generated'], grad.inputs[0]); wl.new(grad.outputs['Z'], sky.inputs['Fac'])
wl.new(sky.outputs['Color'], mix.inputs[6]); wl.new(ramp.outputs['Color'], mix.inputs[7])
wl.new(mix.outputs[2], bgn.inputs['Color']); wl.new(bgn.outputs[0], wout.inputs[0])

# ---------------------------------------------------------------------------
# Cameras: framed like photos, slightly off level, shallow focus up close
# ---------------------------------------------------------------------------
def camera(name, loc, target, lens, roll=0.0, focus=None, fstop=2.8):
    d = bpy.data.cameras.new(name); d.lens = lens
    o = bpy.data.objects.new(name, d); o.location = loc
    scene.collection.objects.link(o)
    q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    q.rotate_axis('Z', deg(roll)); o.rotation_euler = q
    if focus is not None:
        d.dof.use_dof = True; d.dof.focus_distance = (Vector(focus) - Vector(loc)).length; d.dof.aperture_fstop = fstop
    return o

cams = {
    'hero': camera('Cam Hero', (-1.9, -8.6, 1.35), (4.8, 0.9, 1.55), 32, roll=-1.2, focus=(SX, SY, 1.0), fstop=4),
    'close': camera('Cam Close', (3.75, -0.75, 0.92), (5.35, 0.3, 0.74), 42, roll=1.0, focus=(CX - 0.1, CY - 0.15, CZ + 0.1), fstop=2.0),
    'overview': camera('Cam Overview', (-9, -14, 11), (4.2, 0.5, 0.6), 35),
}

# ---------------------------------------------------------------------------
# Render settings
# ---------------------------------------------------------------------------
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: scene.render.engine = eng; break
    except Exception: pass
r = scene.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 900, 100
for attr, val in (('taa_render_samples', 96), ('use_volumetric_shadows', True), ('use_raytracing', True)):
    try: setattr(scene.eevee, attr, val)
    except Exception: pass
try: scene.eevee.ray_tracing_method = 'SCREEN'
except Exception: pass
try: scene.view_settings.view_transform = 'AgX'
except Exception: pass
for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
    try: scene.view_settings.look = look; break
    except Exception: pass
try: scene.view_settings.exposure = 0.55
except Exception: pass


def add_bloom():
    """Bloom so lamps and fireflies glow, plus a soft vignette and film grain."""
    try:
        tree = bpy.data.node_groups.new('Post', 'CompositorNodeTree')
        scene.compositing_node_group = tree
        out = tree.nodes.new('NodeGroupOutput')
        tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    except Exception:
        scene.use_nodes = True
        tree = scene.node_tree; tree.nodes.clear()
        out = tree.nodes.new('CompositorNodeComposite')
    rl = tree.nodes.new('CompositorNodeRLayers'); gl = tree.nodes.new('CompositorNodeGlare')
    try: gl.glare_type = 'BLOOM'
    except Exception: pass
    for name, val in (('Type', 'Bloom'), ('Threshold', 0.8), ('Strength', 0.6), ('Size', 0.6)):
        s = gl.inputs.get(name)
        if s is not None:
            try: s.default_value = val
            except Exception: pass
    tree.links.new(rl.outputs['Image'], gl.inputs['Image'])
    last = gl.outputs['Image']
    # vignette: darken corners with a soft ellipse mask
    try:
        mask = tree.nodes.new('CompositorNodeEllipseMask')
        for k, v in (('Size', (0.95, 0.85)), ('Width', 0.95), ('Height', 0.85)):
            s = mask.inputs.get(k)
            if s is not None:
                try: s.default_value = v
                except Exception: pass
        for k in ('width', 'height'):
            if hasattr(mask, k): setattr(mask, k, 0.95 if k == 'width' else 0.85)
        blur = tree.nodes.new('CompositorNodeBlur')
        for k, v in (('Size', (300, 300)),):
            s = blur.inputs.get(k)
            if s is not None:
                try: s.default_value = v
                except Exception: pass
        if hasattr(blur, 'size_x'): blur.size_x = blur.size_y = 300
        tree.links.new(mask.outputs[0], blur.inputs[0])
        mul = tree.nodes.new('CompositorNodeMixRGB') if 'CompositorNodeMixRGB' in dir(bpy.types) else tree.nodes.new('ShaderNodeMix')
        try: mul.blend_type = 'MULTIPLY'
        except Exception: pass
        if mul.bl_idname == 'ShaderNodeMix':
            mul.data_type = 'RGBA'
            mul.inputs[0].default_value = 0.55
            tree.links.new(last, mul.inputs[6]); tree.links.new(blur.outputs[0], mul.inputs[7]); last = mul.outputs[2]
        else:
            mul.inputs[0].default_value = 0.55
            tree.links.new(last, mul.inputs[1]); tree.links.new(blur.outputs[0], mul.inputs[2]); last = mul.outputs[0]
    except Exception as e:
        print('VIGNETTE SKIPPED', e)
    tree.links.new(last, out.inputs[0])
    return tree

try: add_bloom()
except Exception as e: print('POST SKIPPED', e)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'night_bus_stop.blend'))

os.makedirs(OUT, exist_ok=True)
for key in ('hero', 'close'):
    scene.camera = cams[key]
    r.filepath = os.path.join(OUT, f'bus_stop_{key}.png')
    bpy.ops.render.render(write_still=True)

# clay breakdown: workbench with cavity shading shows the modeling
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.8, 0.78, 0.74); sh.show_cavity = True; sh.show_shadows = True
try: sh.cavity_type = 'BOTH'
except Exception: pass
fog.hide_render = True
scene.view_settings.view_transform = 'Standard'
try: scene.compositing_node_group = None
except Exception:
    try: scene.use_nodes = False
    except Exception: pass
scene.camera = cams['overview']
r.filepath = os.path.join(OUT, 'bus_stop_overview.png')
bpy.ops.render.render(write_still=True)
print('DONE', OUT)
