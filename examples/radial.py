"""RADIAL / 03 • build in a fresh background Blender process."""
import sys
from pathlib import Path
from math import pi, sin, cos, tau
import bpy
from mathutils import Vector

base = Path(__file__).resolve().parents[1]
for name in ('part-kit', 'linkage', 'loop-check'):
    sys.path.insert(0, str(base / 'skills' / ('blender-' + name) / 'scripts'))
from parts import box, wheel, pivot
from linkage import bake
from loop_check import audit, require

R, L, N = .55, 2.06, 48
FRONT = (pi/2, 0, 0)
if not bpy.app.background:
    raise RuntimeError('Use --background in a fresh Blender process')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_x, scene.render.resolution_y = 800, 640
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, N
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Navy')
scene.world.color = (.07, .095, .15)


def paint(name, color, metal=.6, rough=.28, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    shader = m.node_tree.nodes.get('Principled BSDF').inputs
    shader['Base Color'].default_value = m.diffuse_color
    shader['Metallic'].default_value = metal
    shader['Roughness'].default_value = rough
    shader['Emission Color'].default_value = m.diffuse_color
    shader['Emission Strength'].default_value = glow
    return m


copper = paint('Anodized orange', (.93, .19, .035), .62, .24)
steel = paint('Machined steel', (.45, .53, .61), .82, .24)
ink = paint('Gunmetal', (.037, .058, .09), .78)
black = paint('Graphite', (.009, .015, .022), .27, .35)
blue = paint('Coolant', (.025, .69, 1), .12, .2, 2)
white = paint('Ivory', (.92, .8, .6), .18)
back = paint('Backdrop', (.008, .017, .033), .08, .65)


def disc(name, parent, pos, r, d, mat, bore=0, sides=64):
    return wheel(name, parent, pos, r, d, mat, min(.014, d/5), FRONT, sides, bore)


def light(name, xyz, target, power, color, size, height):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.color = power, color
    data.shape, data.size, data.size_y = 'RECTANGLE', size, height
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = xyz
    obj.rotation_euler = (Vector(target)-Vector(xyz)).to_track_quat('-Z', 'Y').to_euler()


box('Studio', None, (0, 5, 0), (40, .1, 40), back, 0)
root = pivot('Assembly')
disc('Case', root, (0, .75, 0), 1.24, .3, ink)
disc('Outer lip', root, (0, .57, 0), 1.23, .09, steel, 1.13)
disc('Light track', root, (0, .51, 0), 1.11, .03, blue, 1.085)
for i in range(12):
    a = i*tau/12
    disc('Case bolt', root, (1.18*sin(a), .51, 1.18*cos(a)), .043, .07, black, sides=6)

shaft = pivot('Shaft', root)
disc('Flywheel', shaft, (0, .42, 0), .965, .23, black)
disc('Flywheel rim', shaft, (0, .31, 0), .96, .06, copper, .88)
disc('Journal', shaft, (0, .28, 0), .36, .06, steel)
disc('Crank pin', shaft, (0, -.05, R), .108, .71, steel)
disc('Keeper', shaft, (0, -.42, R), .16, .08, copper)
disc('Socket', shaft, (0, -.47, R), .082, .04, ink, sides=6)
for i in range(3):
    a = pi + (i-1)*.52
    disc('Weight', shaft, (.65*sin(a), .29, .65*cos(a)), .125, .035, steel)

stations = []
joints = []
pin = pivot('CrankPoint', shaft, (0, 0, R))
for i in range(3):
    a = tau*i/3
    axis = pivot('Station_%d' % i, root)
    axis.rotation_euler.y = a
    y = (i-1)*.215
    rod = pivot('Rod_%d' % i, axis, (0, y, 0))
    piston = pivot('Piston_%d' % i, axis, (0, y, 0))
    stations.append((a, rod, piston))
    joints.append((rod, pivot('End', rod, (0, 0, L)), piston))
    for side in (-1, 1):
        x = side*.61
        box('Slide', axis, (x, y+.13, 2.32), (.115, .28, 2.11), ink, .035)
        box('Edge', axis, (x, y-.02, 2.32), (.042, .035, 1.97), steel, .008)
        for k in range(5):
            box('Graduation', axis, (x, y-.046, 1.58 + .32*k), (.09, .018, .024), blue, .004)
    for k in range(4):
        wheel('Fin', axis, (0, y, 3.29 + k*.11), .76-.035*k, .065, steel if k==0 else ink)
    wheel('Head', axis, (0, y, 3.47), .58, .43, ink)
    wheel('Seal', axis, (0, y, 3.65), .58, .052, copper)
    wheel('Plug', axis, (0, y, 3.76), .245, .15, steel, sides=6)
    box('Beam', rod, (0, 0, L/2), (.225, .135, L-.2), steel, .032)
    box('Web', rod, (0, -.065, L/2), (.11, .02, L-.47), ink, .009)
    disc('Big end', rod, (0, 0, 0), .248, .184, copper, .112)
    disc('Bearing', rod, (0, -.096, 0), .197, .023, steel, .112)
    wheel('Skirt', piston, (0, 0, .16), .497, .69, copper, .033)
    for k in range(3):
        wheel('Compression band', piston, (0, 0, .26+.089*k), .504, .041, black, .006)
    wheel('Crown', piston, (0, 0, .54), .51, .085, steel)
    disc('Boss', piston, (0, -.463, 0), .185, .12, ink)
    disc('Wrist pin', piston, (0, -.53, 0), .131, .06, steel)
    disc('Hex', piston, (0, -.568, 0), .072, .04, black, sides=6)

bake(shaft, stations, R, L, N, phase=.7)
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Studio lens'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (4, -21, 5.8)
cam.rotation_euler = (Vector((0, 0, .64))-cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.type, cam.data.ortho_scale = 'ORTHO', 9.45
light('Key', (-4, -5, 6), (0, 0, 1), 1050, (1, .87, .72), 4, 6)
light('Strip', (5, -2, 2), (0, 0, 0), 900, (.47, .76, 1), 2, 6)
light('Lower', (0, -3, -5), (0, 0, 0), 600, (.54, .72, 1), 6, 1)
light('Edge', (-3, 0.6, 3), (0, 0, 0), 510, (.4, .75, 1), 1, 4)


def verify(frame):
    hub = pin.matrix_world.translation
    for rod, end, piston in joints:
        start, tip = rod.matrix_world.translation, end.matrix_world.translation
        require(abs((start-tip).length-L) < 1e-5, f'Rod length at {frame}')
        require((tip-piston.matrix_world.translation).length < 1e-5, f'Wrist at {frame}')
        require(abs(start.x-hub.x) + abs(start.z-hub.z) < 1e-5, f'Crank at {frame}')
        require(abs(piston.location.z-L) <= R+1e-5, f'Stroke at {frame}')


scene.frame_set(1)
audit(scene, bpy.context.evaluated_depsgraph_get(), root.children_recursive, verify)

if '--' in sys.argv:
    output = Path(sys.argv[sys.argv.index('--')+1]).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = '//frames/radial_'
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
