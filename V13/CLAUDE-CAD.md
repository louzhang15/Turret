# Claude CAD task • V13

Use the public repository https://github.com/louzhang15/Turret on `main`. Work only in V13. Read [the hardware guide](BUILD-REVIEW.md) and [the review checklist](CLAUDE-REVIEW.md). I want you to **create the editable CAD, show it to me in 3D and give me files I can actually slice**. Go beyond advice and feasibility analysis.

## Start from GitHub

Use a fresh working directory. Fetch the actual binaries along with the documentation. If git is unavailable, download [the main source archive](https://github.com/louzhang15/Turret/archive/refs/heads/main.zip) directly and extract it. Keep V13/build/inputs intact. The versioned release has older contents.

```sh
git clone --depth 1 --branch main https://github.com/louzhang15/Turret.git
cd Turret/V13
git rev-parse HEAD
python verification/preview.py ../../V13-view
```

The preview needs NumPy and trimesh 5.2.2. Open V13-assembly.html and V13-handset.html in the output folder. These show the saved reference meshes. Regenerate after rebuilding the CAD. If you cannot fetch the source, state what access is missing and do not claim to have opened the files.

## Deliverables

1. Open V13.step, Handset.step and axle_spacer.step. Show the current assembled model first. Use a rotatable 3D artifact or a standalone offline HTML viewer with the real mesh, named parts, orbit, zoom, hide/show hardware and an exploded view. Include front, side, underside and internal views. Keep the handset separate. If the viewer cannot run, supply STEP and rendered views generated from actual geometry. Never use an illustration as CAD evidence.
2. Read BUILD-REVIEW.md for my kit, then the assembly PDF, drive-fit, head-fit and controls-fit. This is a tabletop camera game with a physical score button, LED and virtual scoring. Preserve the existing controller, cable service access, table clamps and printable construction. Do not mix in Bubble-machine or older turret geometry.
3. Use the existing CadQuery generator and bundled inputs in V13/build. Keep the original untouched and rebuild a working copy with python build/make.py from V13. Keep units in mm and preserve coordinate frames. Maintain editable dimensions for the purchased 38 mm STEPPERONLINE, 6810-2RS, 608ZZ, MG90S, Arduino Nano, joystick and fasteners. Compare measured parts to the reference before changing them. For each mismatch, change the generator at the source, regenerate and report the exact difference. Leave already fitting geometry alone.
4. Prioritize the two Hall sensor locations and camera saddle. Do not assume the bare sensor pockets fit breakout boards or the 5733 saddle fits a finished webcam. Identify any missing measurements with one short, annotated request. Continue the other subassemblies. Keep any unverified replacement bracket separate and parametric. Check sensor polarity and gaps, pan and tilt sweeps, gear mesh, mounting holes, cable bends, screwdriver access, insert depth, support removal and webcam load. Include a quick fit coupon for each changed tight interface before full prints.
5. Export a complete review package with the editable source, assembled and handset STEP files, one watertight STL per unique printable design, a quantity manifest, a separate fit-test folder, and a ZIP. Keep nonprinted hardware and table geometry out of the slicer. Include a slicer-ready 3MF only if you can verify bed size, units, orientations and quantities. Show me what to print first, which parts to print twice, PETG settings, supports, fasteners, and which old STLs must be replaced. Mark unresolved parts HOLD outside the ready folder. Regenerate the 3D viewer from the final outputs.
6. Apply CLAUDE-REVIEW.md to your revised copy. Verify the files reopen, compare the STEP to the regenerated meshes, and report actual measurements and test results. Identify stale tests and fix their inputs. Give separate verdicts for test prints, full printing, assembly and power. Keep the purchased hardware and any assumptions distinct. Do not claim a physical test or create placeholder files. No purchases, pushing, flashing or motor commands.

If you lack filesystem or Python execution, say exactly what is unavailable and provide runnable code and commands for a local Claude Code session. Do not stop at a text summary if you can produce files.
