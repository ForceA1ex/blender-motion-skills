"""Small editable hard-surface primitives. Dimensions are in scene units."""
import bpy
from math import sin, cos, tau


def finish(name, obj, parent, xyz, material=None, bevel=0, rotation=(0, 0, 0)):
    obj.name = ('SM_' if obj.type == 'MESH' else 'Pivot_') + name
    obj.parent = parent
    obj.location = xyz
    obj.rotation_euler = rotation
    if material:
        obj.data.materials.append(material)
    if bevel:
        edge = obj.modifiers.new('Edge radius', 'BEVEL')
        edge.width, edge.segments, edge.harden_normals = bevel, 3, True
        obj.modifiers.new('Face normals', 'WEIGHTED_NORMAL')
    return obj


def pivot(name, parent=None, xyz=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_size = .08
    return finish(name, obj, parent, xyz)


def box(name, parent, xyz, size, material, bevel=.02, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    for v in obj.data.vertices:
        for i, d in enumerate(size):
            v.co[i] *= d
    return finish(name, obj, parent, xyz, material, bevel, rotation)


def wheel(name, parent, xyz, radius, depth, material, bevel=.012,
          rotation=(0, 0, 0), sides=64, bore=0):
    """Cylinder or closed annulus with a real through hole along Z."""
    if not (0 <= bore < radius and depth > 0 and sides >= 3):
        raise ValueError('Invalid wheel dimensions')
    if not bore:
        bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=depth)
        obj = bpy.context.object
    else:
        verts, faces = [], []
        for r, z in [(radius, -depth/2), (radius, depth/2),
                     (bore, depth/2), (bore, -depth/2)]:
            verts.extend((r*cos(tau*i/sides), r*sin(tau*i/sides), z) for i in range(sides))
        for j in range(4):
            a, b = j*sides, ((j+1) % 4)*sides
            for i in range(sides):
                k = (i+1) % sides
                faces.append((a+i, a+k, b+k, b+i))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
    return finish(name, obj, parent, xyz, material, bevel, rotation)
