---
name: blender-linkage
description: Animate slider-crank mechanisms, radial engines, pumps and reciprocating machinery with Blender Python. Use when rigid rods, journals or sliders must stay connected through a repeatable cycle.
---
# Constrained mechanical motion

Use a single driving angle. Choose units, crank radius R, rod length L, shaft speed and frame rate. For one revolution use N = 60 × fps / rpm samples. If N is fractional, choose a longer integer number of revolutions or disclose the effective speed after rounding. Increase sample density to avoid aliasing on fast mechanisms.

## Rig convention

Read [scripts/linkage.py](scripts/linkage.py). Work in the local XZ plane. Parent each station to an empty rotated by the station angle about Y. Place its slider on local +Z. Put the rod origin at the crank journal, with the far endpoint at local (0, 0, L). Match Y offsets within a station. The common pin travels around Y from +Z toward +X.

For each station, subtract its angle from the shaft angle before calling `solve`. The function returns crank x, crank z, slider z and rod tilt. It requires 0 < R < L. The stroke is 2R. Keep the rod rigid. Scale changes conceal incorrect joint placement.

## Bake and review

Use `bake(shaft, [(axis_angle, rod, slider)], R, L, N)` on fresh unkeyed pivots in Blender 4.5. It writes frame 1 through N+1 inclusive and sets linear interpolation between per-frame samples. Render 1 through N only. Use denser sampling or analytic drivers for subframe evaluation and motion blur. Preserve the existing rig when adapting an animated file.

Check mid-stroke, reversal, phase offsets and the closing pose. Compare joint positions in world space. Verify actual rod length, stroke and pin alignment each frame. For a staggered crank pin, compare the transverse axes and separately check the pin covers all axial offsets.
