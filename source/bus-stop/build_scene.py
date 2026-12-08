"""Night Bus Stop: a stylized low-poly forest bus stop lit by lanterns.

Run headless to rebuild the scene and render the portfolio shots:
    /Applications/Blender.app/Contents/MacOS/Blender -b --python build_scene.py -- <output_dir>
The .blend is saved next to this script so it can be opened and edited.
"""
import bpy, math, os, random, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(__file__)
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def hex_rgba(h, a=1.0):
    h = h.lstrip('#')
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


def mat(name, color, rough=0.8, emit=None, strength=0.0, alpha=1.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = hex_rgba(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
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
    'ground': mat('Ground', '#1b2a2c', 1.0),
    'road': mat('Asphalt', '#24252e', 0.9),
    'line': mat('Road Line', '#d8c27a', 0.6, '#d8c27a', 0.15),
    'curb': mat('Curb', '#5d5d6a', 0.9),
    'walk': mat('Sidewalk', '#3e3f4a', 0.95),
    'metal': mat('Painted Metal', '#2d3a4a', 0.45, metal=0.6),
    'roof': mat('Shelter Roof', '#8a3a2e', 0.6),
    'glass': mat('Glass', '#1a2433', 0.05, alpha=0.28),
    'wood': mat('Bench Wood', '#8a5a3a', 0.7),
    'sign': mat('Sign', '#2f6fae', 0.5, '#2f6fae', 0.4),
    'white': mat('Sign White', '#f4f1ff', 0.5, '#f4f1ff', 0.6),
    'lamp': mat('Lamp Glow', '#ffcf8a', 0.4, '#ffb45a', 14.0),
    'lantern': mat('Paper Lantern', '#e8865a', 0.6, '#ff9a50', 9.0),
    'trunk': mat('Bark', '#3a2a22', 1.0),
    'pine': mat('Pine', '#2f6a55', 0.9),
    'pine2': mat('Pine Dark', '#25574a', 0.9),
    'rock': mat('Rock', '#4a4a58', 0.95),
    'fly': mat('Firefly', '#ffd84a', 0.5, '#ffd84a', 12.0),
    'moon': mat('Moon', '#f4ecc8', 0.5, '#f4ecc8', 6.0),
    'bag': mat('Backpack', '#5a6e3a', 0.8),
    'strap': mat('Strap', '#2e3a22', 0.8),
}


def add(prim, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), material=None, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + prim + '_add')(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    if material: o.data.materials.append(material)
    return o


def flat(o):
    for p in o.data.polygons: p.use_smooth = False


def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


def move_to(objs, col):
    for o in objs:
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)

# --- Ground and road -------------------------------------------------------
env = []
env.append(add('plane', 'Ground', (0, 0, 0), (40, 40, 1), material=M['ground']))
env.append(add('plane', 'Road', (0, 0, 0.01), (3, 40, 1), material=M['road']))
for y in range(-38, 40, 4):
    env.append(add('plane', 'Road Line', (0, y, 0.02), (0.08, 0.9, 1), material=M['line']))
env.append(add('cube', 'Curb', (3.15, 0, 0.08), (0.15, 40, 0.08), material=M['curb']))
env.append(add('cube', 'Sidewalk', (4.6, 0, 0.06), (1.3, 40, 0.06), material=M['walk']))

# --- Bus shelter -------------------------------------------------------------
shelter = []
SX, SY = 5.0, 0.0
for dx in (-0.85, 0.85):
    for dy in (-1.6, 1.6):
        shelter.append(add('cube', 'Post', (SX + dx, SY + dy, 1.25), (0.05, 0.05, 1.2), material=M['metal']))
roof = add('cube', 'Roof', (SX + 0.05, SY, 2.5), (1.15, 1.85, 0.06), (0, math.radians(-6), 0), material=M['roof'])
shelter.append(roof)
shelter.append(add('cube', 'Back Glass', (SX + 0.85, SY, 1.3), (0.02, 1.55, 0.95), material=M['glass']))
shelter.append(add('cube', 'Side Glass', (SX + 0.0, SY + 1.6, 1.3), (0.8, 0.02, 0.95), material=M['glass']))
for i, z in enumerate((0.48, 0.56)):
    shelter.append(add('cube', 'Bench Slat', (SX + 0.45 + i * 0.12, SY, z), (0.06, 1.2, 0.025), material=M['wood']))
for i in range(3):
    shelter.append(add('cube', 'Bench Back Slat', (SX + 0.72, SY, 0.75 + i * 0.13), (0.02, 1.2, 0.04), material=M['wood']))
for dy in (-1.0, 1.0):
    shelter.append(add('cube', 'Bench Leg', (SX + 0.5, SY + dy, 0.24), (0.04, 0.04, 0.24), material=M['metal']))
# backpack: rounded body, front pocket, top flap and two straps
BX, BY = SX + 0.52, SY + 0.55
for name, loc, sc, m in (('Backpack', (BX, BY, 0.8), (0.13, 0.19, 0.22), 'bag'),
                         ('Backpack Pocket', (BX - 0.13, BY, 0.72), (0.04, 0.14, 0.1), 'bag'),
                         ('Backpack Flap', (BX - 0.03, BY, 1.0), (0.13, 0.18, 0.04), 'strap'),
                         ('Strap', (BX + 0.12, BY - 0.09, 0.82), (0.025, 0.025, 0.2), 'strap'),
                         ('Strap', (BX + 0.12, BY + 0.09, 0.82), (0.025, 0.025, 0.2), 'strap')):
    o = add('cube', name, loc, sc, material=M[m])
    b = o.modifiers.new('Bevel', 'BEVEL'); b.width = min(sc) * 0.6; b.segments = 3
    shelter.append(o)
# hanging paper lantern under the roof
shelter.append(add('cylinder', 'Lantern Cord', (SX - 0.3, SY - 0.5, 2.2), (0.006, 0.006, 0.25), material=M['metal'], vertices=6))
shelter.append(add('uv_sphere', 'Paper Lantern', (SX - 0.3, SY - 0.5, 1.85), (0.16, 0.16, 0.2), material=M['lantern'], segments=10, ring_count=6))

# bus stop sign
shelter.append(add('cylinder', 'Sign Pole', (3.7, -2.6, 1.3), (0.04, 0.04, 1.3), material=M['metal'], vertices=8))
sign = add('cylinder', 'Sign', (3.7, -2.6, 2.55), (0.32, 0.32, 0.03), (math.radians(90), 0, math.radians(90)), material=M['sign'], vertices=24)
shelter.append(sign)
shelter.append(add('cube', 'Sign Bus Icon', (3.665, -2.6, 2.55), (0.01, 0.17, 0.1), material=M['white']))

# street lamp with a lantern head
lamp = []
LX, LY = 3.6, 3.2
lamp.append(add('cylinder', 'Lamp Pole', (LX, LY, 1.7), (0.06, 0.06, 1.7), material=M['metal'], vertices=8))
lamp.append(add('cube', 'Lamp Arm', (LX - 0.35, LY, 3.35), (0.35, 0.03, 0.03), material=M['metal']))
lamp.append(add('cube', 'Lantern Cap', (LX - 0.7, LY, 3.18), (0.16, 0.16, 0.04), material=M['metal']))
lamp.append(add('cube', 'Lantern Glow', (LX - 0.7, LY, 2.98), (0.11, 0.11, 0.17), material=M['lamp']))

# --- Lights ------------------------------------------------------------------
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
    light('POINT', 'Lamp Light', (LX - 0.7, LY, 2.85), 900, '#ffb066', 0.15),
    light('AREA', 'Shelter Light', (SX, SY, 2.4), 160, '#ffcf8a', 1.4),
    light('POINT', 'Lantern Light', (SX - 0.3, SY - 0.5, 1.8), 120, '#ff9a50', 0.12),
    light('SUN', 'Moonlight', (0, 0, 10), 1.1, '#8a9ce8', rot=(math.radians(50), math.radians(-20), math.radians(-60))),
]

# --- Forest ------------------------------------------------------------------
forest = []
def pine(x, y, s):
    trunk = add('cylinder', 'Trunk', (x, y, 0.5 * s), (0.12 * s, 0.12 * s, 0.5 * s), material=M['trunk'], vertices=6)
    parts = [trunk]
    m = M['pine'] if random.random() < 0.6 else M['pine2']
    for i, (r, h, z) in enumerate(((1.0, 1.4, 1.2), (0.8, 1.2, 2.0), (0.55, 1.0, 2.7))):
        c = add('cone', 'Pine Tier', (x, y, z * s), (r * s, r * s, h * s * 0.5), (0, 0, random.random() * 6), material=m, vertices=7)
        flat(c); parts.append(c)
    return parts

spots = []
for _ in range(400):
    x, y = random.uniform(-30, 30), random.uniform(-30, 30)
    if -4.5 < x < 7.5 and -9 < y < 9: continue          # keep road and stop clear
    if -4.5 < x < 4.5: continue                          # keep the road corridor open
    if any((x - a) ** 2 + (y - b) ** 2 < 4.5 for a, b in spots): continue
    spots.append((x, y))
    if len(spots) > 120: break
for x, y in spots:
    forest += pine(x, y, random.uniform(1.1, 2.1))
# a few trees close behind the shelter to frame it
for x, y, s in ((8.6, -2.5, 1.9), (9.2, 1.8, 2.3), (7.9, 4.6, 1.5), (8.4, -6.0, 2.0), (-6.2, 6.5, 2.2), (-5.8, -4.0, 1.7)):
    forest += pine(x, y, s)
for _ in range(14):
    r = add('ico_sphere', 'Rock', (random.uniform(5.8, 9), random.uniform(-8, 8), 0.05), (random.uniform(.15, .4),) * 3, material=M['rock'], subdivisions=1)
    r.scale.z *= 0.6; flat(r); forest.append(r)

fx = []
for _ in range(36):
    fx.append(add('ico_sphere', 'Firefly', (random.uniform(-3, 10), random.uniform(-8, 8), random.uniform(0.4, 2.6)), (0.025,) * 3, material=M['fly'], subdivisions=1))
fx.append(add('uv_sphere', 'Moon', (-40, 60, 26), (3.2,) * 3, material=M['moon']))

# light fog so the lamps bloom into the air
fog = add('cube', 'Fog Volume', (2, 0, 6), (30, 30, 6))
fm = bpy.data.materials.new('Fog'); fm.use_nodes = True
nt = fm.node_tree; nt.nodes.clear()
vol = nt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = 0.02
vol.inputs['Color'].default_value = hex_rgba('#9aa4e0')
out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(vol.outputs[0], out.inputs['Volume'])
fog.data.materials.append(fm)

move_to(env, collection('Environment'))
move_to(shelter, collection('Bus Shelter'))
move_to(lamp, collection('Street Lamp'))
move_to(forest, collection('Forest'))
move_to(fx + [fog], collection('Atmosphere'))
move_to(lights, collection('Lights'))

# --- World: night sky with stars ---------------------------------------------
world = bpy.data.worlds.new('Night'); scene.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; wn.clear()
tc = wn.new('ShaderNodeTexCoord'); vor = wn.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 260
ramp = wn.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
ramp.color_ramp.elements[1].position = 0.035; ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
grad = wn.new('ShaderNodeSeparateXYZ'); sky = wn.new('ShaderNodeValToRGB')
sky.color_ramp.elements[0].color = hex_rgba('#2a3470'); sky.color_ramp.elements[1].position = 0.5; sky.color_ramp.elements[1].color = hex_rgba('#05061a')
mix = wn.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'ADD'
bgn = wn.new('ShaderNodeBackground'); bgn.inputs['Strength'].default_value = 1.0
wout = wn.new('ShaderNodeOutputWorld')
wl.new(tc.outputs['Generated'], vor.inputs['Vector']); wl.new(vor.outputs['Distance'], ramp.inputs['Fac'])
wl.new(tc.outputs['Generated'], grad.inputs[0]); wl.new(grad.outputs['Z'], sky.inputs['Fac'])
wl.new(sky.outputs['Color'], mix.inputs[6]); wl.new(ramp.outputs['Color'], mix.inputs[7])
wl.new(mix.outputs[2], bgn.inputs['Color']); wl.new(bgn.outputs[0], wout.inputs[0])

# --- Cameras -------------------------------------------------------------------
def camera(name, loc, target, lens):
    d = bpy.data.cameras.new(name); d.lens = lens
    o = bpy.data.objects.new(name, d); o.location = loc
    scene.collection.objects.link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

cams = {
    'hero': camera('Cam Hero', (-2.6, -9.5, 1.6), (4.6, 0.6, 1.5), 30),
    'close': camera('Cam Close', (2.2, -0.1, 1.15), (5.4, 0.25, 1.22), 26),
    'overview': camera('Cam Overview', (-9, -14, 11), (4.2, 0.5, 0.6), 35),
}

# --- Render settings -------------------------------------------------------------
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: scene.render.engine = eng; break
    except Exception: pass
r = scene.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 900, 100
try: scene.eevee.taa_render_samples = 64
except Exception: pass
for attr in ('use_volumetric_shadows',):
    try: setattr(scene.eevee, attr, True)
    except Exception: pass
try: scene.view_settings.view_transform = 'AgX'
except Exception: pass
for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
    try: scene.view_settings.look = look; break
    except Exception: pass

try: scene.view_settings.exposure = 0.5
except Exception: pass

# bloom so lamps and fireflies glow (compositor API changed in Blender 5)
def add_bloom():
    try:
        tree = bpy.data.node_groups.new('Bloom', 'CompositorNodeTree')
        scene.compositing_node_group = tree
        rl = tree.nodes.new('CompositorNodeRLayers'); gl = tree.nodes.new('CompositorNodeGlare')
        out = tree.nodes.new('NodeGroupOutput')
        tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    except Exception:
        scene.use_nodes = True
        tree = scene.node_tree; tree.nodes.clear()
        rl = tree.nodes.new('CompositorNodeRLayers'); gl = tree.nodes.new('CompositorNodeGlare')
        out = tree.nodes.new('CompositorNodeComposite')
    for attr, val in (('glare_type', 'BLOOM'),):
        try: setattr(gl, attr, val)
        except Exception: pass
    for name, val in (('Type', 'Bloom'), ('Threshold', 0.8), ('Strength', 0.6), ('Size', 0.6)):
        s = gl.inputs.get(name)
        if s is not None:
            try: s.default_value = val
            except Exception: pass
    tree.links.new(rl.outputs['Image'], gl.inputs['Image'])
    tree.links.new(gl.outputs['Image'], out.inputs[0])
    return tree
try:
    BLOOM = add_bloom()
except Exception as e:
    print('BLOOM SKIPPED', e)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'night_bus_stop.blend'))

os.makedirs(OUT, exist_ok=True)
for key in ('hero', 'close'):
    scene.camera = cams[key]
    r.filepath = os.path.join(OUT, f'bus_stop_{key}.png')
    bpy.ops.render.render(write_still=True)

# clay breakdown: workbench with cavity shading shows the modeling
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_shadows = True
try: sh.cavity_type = 'BOTH'
except Exception: pass
fog.hide_render = True
scene.view_settings.view_transform = 'Standard'
scene.camera = cams['overview']
r.filepath = os.path.join(OUT, 'bus_stop_overview.png')
bpy.ops.render.render(write_still=True)
print('DONE', OUT)
