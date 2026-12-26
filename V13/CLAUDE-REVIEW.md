# Independent V13 build review

Use the current [V13 source on main](https://github.com/louzhang15/Turret/tree/main/V13) in a session that can download files and run Python. When reviewing a proposed revision, compare it with that baseline.

---

Act as the independent mechanical, electronics and firmware reviewer for the V13 tabletop camera game. Decide whether I can assemble and commission it with the kit in V13/BUILD-REVIEW.md. It uses a red indicator LED, laptop camera scoring and a manual score button. Stay within that design. Inspect the actual checkout. Do not change the original files or send hardware commands.

Record the commit with `git rev-parse HEAD` when available. Confirm V13/BUILD-REVIEW.md and V13/verification/kit_fit.py exist. If absent, fetch a clean copy of `main` from https://github.com/louzhang15/Turret in a separate directory. Preserve any revised files under review. Read the build review, illustrated assembly guide, controller notes, wiring PDF, drive-fit, controls-fit, head-fit, VALIDATION and scoring instructions. Treat vendor descriptions as nominal and any example measurements as unverified. Keep the Bubble-machine files out of the analysis.

1. Return separate GO, CONDITIONAL or NO-GO verdicts for test printing, full printing, unpowered assembly, powered homing and tracking. State the first blocking step, why, and the fastest way to resolve it.
2. Map each kit item to the CAD using its actual dimensions, coordinate frame and tolerance. Check the 38 mm motor, shaft shoulder and grub contact, mesh/backlash, seal and shield clearances, tilt axle, screw type and engagement, insert spacing, horn and bearing assembly order, tool access, clamp creep, cable travel, pinches and added camera torque. Distinguish the 6810 pan bearing from the 608 tilt bearing. Reconcile every fastener quantity. Identify which button heads can be used without changing the CAD.
3. Inspect both Hall locations independently. Can a complete SENS-M-10 board fit, switch correctly and clear motion? Check D6 and D12 against the actual firmware. Treat the sensor markings, joystick board, regulator, driver revision, switch, fuse and camera model as unresolved until supported. Check driver orientation, logic levels, servo peaks, protection, wire routing, thermal margin, home loss, stale frames, manual override and key reload. No motor activation during this review.
4. In a disposable copy, run the commands below from V13. Capture exact commands, dependency versions and failures. Compare a clean rebuild against the checked-in outputs by dimensions and solid counts. Never infer a current pass from an old log. If execution is unavailable, state which checks you could not perform. Do not replace missing measurements with guesses.

```sh
python verification/kit_fit.py
python -c "import subprocess,sys; [subprocess.run([sys.executable, 'verification/'+n+'.py'],check=True) for n in 'release_check print_check step_check check bearing_check sealed_fit spacer_fit axle_path assembly_access bracket_access key_fit led_fit purchase_fit frame_check'.split()]"
```

Run scripts with assertions enabled. The checks use Python, NumPy, manifold3d, CadQuery, pypdf and scikit-fem. In a separate scratch copy run `python build/make.py` before repeating the checks. Read the source for additional dependencies. Run controller and scoring tests according to their documentation if available. Separate static geometry, simulations, software tests and physical evidence.

5. Produce a table of findings with file and part names, measured versus required values, severity, proposed edits in mm, affected STEP/STL files and a regression test. List only missing or incompatible hardware. Finish with an ordered print and dry-fit plan, a safe bench verification plan, and the minimum photos or caliper readings needed from me. Give no blanket certification.
