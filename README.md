# Blender Motion Skills

**RADIAL / 03** · A working three-piston animation built entirely in Blender Python. Three Codex skills take it from machined parts to a checked two-second loop.

![Orange pistons driving a shared steel crank in a three-cylinder radial assembly](docs/radial.gif)

[Русская инструкция](docs/ru.md) · [Editable scene and MP4](https://github.com/ForceA1ex/blender-motion-skills/releases/tag/v1.0.0) · [Generator](examples/radial.py)

## Build the scene

Tested in Blender 4.5 LTS. From the repository root, run this in a **fresh background process**. The demo resets the scene in that process. Choose a new output path to preserve existing work.

```sh
blender -b --factory-startup --python-exit-code 1 -P examples/radial.py -- build/radial.blend
blender -b build/radial.blend -o //frames/radial_ -a
ffmpeg -framerate 24 -start_number 1 -i build/frames/radial_%04d.png -frames:v 48 -c:v libx264 -pix_fmt yuv420p -crf 16 build/radial.mp4
```

The first command creates the editable scene. The second renders 48 PNGs in Cycles. FFmpeg is optional. Blender includes the Python modules used by the demo. No downloaded models or textures are needed.

## Use the skills with Codex

Copy the desired folders from `skills/` into your Codex skills directory, typically `~/.codex/skills/`. Keep each folder intact and check for existing names before copying. Start a new session and try one of these requests.

| Skill | Example request |
| --- | --- |
| [blender-part-kit](skills/blender-part-kit/SKILL.md) | Build a flywheel with a 12 mm bore, beveled rim and six bolt positions. Keep the shaft pivot editable. |
| [blender-linkage](skills/blender-linkage/SKILL.md) | Animate a 40 mm stroke pump with an 85 mm rod at 30 rpm. Bake a cycle at 24 fps. |
| [blender-loop-check](skills/blender-loop-check/SKILL.md) | Test the joint gaps, camera bounds and closing pose before rendering. Tell me which object fails first. |

## What the demo checks

Change `R` (crank radius), `L` (rod length) or `N` (frames per turn) in the [example](examples/radial.py). Keep 0 < R < L. The stroke equals 2R. The guides and cylinder heads have fixed dimensions, so adjust their clearance if you change the stroke.

The three axes are 120° apart. The rods run at different depths on a shared pin. For each station, the slider height equals the crank height plus the vertical projection of the rod. The scene tests the rod length, pin alignment, stroke, camera framing, mesh closure and loop seam. Frame 49 closes the cycle and stays out of the video.

This is a visual kinematics study. It does not simulate combustion, collisions or manufacturing tolerances. Validate modified geometry and clearances independently.

Run the solver tests without Blender using `python3 -m unittest discover -s tests -v`. For a motion bug report, include Blender version, parameters, first failing frame and expected joint positions.

[MIT license](LICENSE)
