"""Analytical slider-crank. Local +Z is the slide axis, +Y is the shaft."""
from math import atan2, cos, isfinite, sin, sqrt


def solve(angle, radius, length):
    """Return crank X, crank Z, slider Z and connecting rod Y rotation."""
    if not (all(map(isfinite, (angle, radius, length))) and 0 < radius < length):
        raise ValueError("Expected a finite angle and 0 < crank radius < rod length")
    x, z = radius * sin(angle), radius * cos(angle)
    rise = sqrt((length - x) * (length + x))
    return x, z, z + rise, atan2(-x, rise)


def bake(crank, stations, radius, length, count, phase=0, first=1):
    """Key a shaft and (axis angle, rod, slider) tuples in their own local frames."""
    from math import tau
    if count < 4:
        raise ValueError("Use at least four samples per revolution")
    stations = list(stations)
    for i in range(count + 1):
        angle = phase + tau * i / count
        crank.rotation_euler.y = angle
        crank.keyframe_insert('rotation_euler', index=1, frame=first + i)
        for axis, rod, piston in stations:
            x, z, height, tilt = solve(angle - axis, radius, length)
            rod.location.x, rod.location.z = x, z
            rod.rotation_euler.y = tilt
            piston.location.z = height
            rod.keyframe_insert('location', frame=first + i)
            rod.keyframe_insert('rotation_euler', index=1, frame=first + i)
            piston.keyframe_insert('location', index=2, frame=first + i)
    for obj in [crank] + [part for _, r, p in stations for part in (r, p)]:
        action = obj.animation_data.action
        action.name = 'AN_' + obj.name
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'LINEAR'
