"""Frame-level regression checks for rigid Blender assemblies."""
import math
import bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view


def require(value, message):
    if not value:
        raise ValueError(message)


def closed_mesh(obj, graph):
    evaluated = obj.evaluated_get(graph)
    bm = bmesh.new()
    try:
        bm.from_mesh(evaluated.data)
        require(bm.faces and all(e.is_manifold for e in bm.edges)
                and all(v.is_manifold for v in bm.verts),
                'Open or non-manifold geometry on ' + obj.name)
        require(bm.calc_volume(signed=True) > 0, 'Check winding on ' + obj.name)
    finally:
        bm.free()


def audit(scene, graph, objects, check_pose=None, margin=.01, tolerance=1e-4):
    """Sample keys including the unrendered closing frame. Restore current time."""
    objects = list(objects)
    saved = scene.frame_current
    start, stop = scene.frame_start, scene.frame_end + 1
    require(objects and scene.camera and start < stop, 'Missing subjects, camera or range')
    try:
        scene.frame_set(start)
        for obj in objects:
            if obj.type == 'MESH':
                closed_mesh(obj, graph)
        initial = {obj: obj.matrix_world.copy() for obj in objects}
        travel = 0
        for f in range(start, stop + 1):
            scene.frame_set(f)
            if check_pose:
                check_pose(f)
            for obj in objects:
                mat = obj.matrix_world
                delta = max(abs(mat[i][j] - initial[obj][i][j]) for i in range(4) for j in range(4))
                require(all(math.isfinite(x) for row in mat for x in row), obj.name + ' is nonfinite')
                if f == stop:
                    require(delta < tolerance, 'Loop drift on ' + obj.name)
                else:
                    travel = max(delta, travel)
                if obj.type != 'MESH':
                    continue
                for corner in obj.evaluated_get(graph).bound_box:
                    cam = scene.camera
                    p = world_to_camera_view(scene, cam, mat @ Vector(corner))
                    require(cam.data.clip_start < p.z < cam.data.clip_end and
                            margin < p.x < 1-margin and margin < p.y < 1-margin,
                            f'Frame {f}: {obj.name} outside camera margin')
        require(travel > tolerance, 'No rigid motion detected')
        print(f'PASS: {len(objects)} subjects, {stop-start} frames + loop closure')
    finally:
        scene.frame_set(saved)
