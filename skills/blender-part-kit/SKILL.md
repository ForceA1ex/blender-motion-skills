---
name: blender-part-kit
description: Build editable mechanical models and product assemblies in Blender Python, including turned parts, real bores, hard edges and reusable pivot hierarchies. Use for procedural rigid models and mechanical props.
---
# Editable assemblies

Work in a new process for a standalone asset. In an existing scene, isolate additions in a collection and preserve the source file. Set the unit scale before choosing tolerances. Distinguish a visual model from a part meant for fabrication.

## From dimensions to geometry

- Establish the mounting face, axle and envelope first. For a moving assembly use one pivot per independent axis, with the mesh offset from its pivot. Keep parent scale at one.
- Import [scripts/parts.py](scripts/parts.py) into Blender via its containing directory. Call `pivot(name, parent, xyz)`, `box(name, parent, xyz, size, material)` and `wheel(name, parent, xyz, radius, depth, material, bore=inner_radius)`. All coordinates are parent-local. Sizes are full extents. A wheel's axis is local Z. Rotate it by π/2 around X to face a camera on negative Y.
- For a stepped shaft, build concentric sections from a table of axial start, end and radius. Use the midpoint for position. Use the difference for depth. Give a bearing a real hole and leave a radial clearance appropriate to the brief.
- Limit bevel width to less than half the smallest wall, then inspect glancing reflections. Keep live bevels in the editable file. Use linked mesh data when repeating identical detail at scale.

## Delivery

Check winding, manifold edges, scale and clearance at motion extremes. For printing, additionally validate the final exported solid, wall thickness and actual millimetre dimensions in the slicer. A collection of overlapping display parts needs separate fabrication work. Save the generator alongside the editable scene.
