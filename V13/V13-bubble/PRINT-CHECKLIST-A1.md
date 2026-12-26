# V13-bubble Bambu Lab A1 Print Checklist

- **Printer:** Bambu Lab A1 (`256 × 256 × 256 mm`, `0.4 mm` nozzle, Textured PEI)
- **Material:** ELEGOO Rapid PETG Black (`1.75 mm`)
- **All `.3mf` plates:** `C:\Users\zloui\Documents\Turret CAD\V13-bubble-package\3mf\`
- **Individual `.stl` parts:** `C:\Users\zloui\Documents\Turret CAD\V13-bubble-package\stl\`
- **Fit-test coupons:** `C:\Users\zloui\Documents\Turret CAD\V13-bubble-package\fit-test\`
- **Full interactive 3D viewer (offline):** `C:\Users\zloui\Documents\Turret CAD\V13-bubble-package\viewer\V13-bubble-assembly.html`

> **Always check Bambu Studio's exact gram estimate** before hitting Print. Estimates below are conservative upper bounds so you never run out of filament mid-plate.

---

## 1. Weekend Queue — Current Spool (~400 g Remaining)

Print in this exact order:

- [ ] **1. `3mf\Plate_01_Fit_Tests_PRINT_FIRST.3mf`** (~50–58 g)
  - Settings: `0.20 mm`, 5 walls, no support. (Sand `axle_spacer` to `1.00 mm`.)
  - Test `6810-2RS` bearing, NEMA 17 D-shaft, M3 screws/inserts, and `SENS-M-10` pocket first!
- [ ] **2. `3mf\Plate_05_Gears_0p12mm.3mf`** (~27–32 g)
  - Settings: **`0.12 mm` layers**, 5 walls, **`100%` infill**, `0.15 mm` elephant-foot comp.
  - Print only after `pinion_shaft_coupon.stl` fits your NEMA 17 D-shaft cleanly.
- [ ] **3. `3mf\Plate_07_Trunnion_Bridge_Bracket_Tray.3mf`** (~130–155 g)
  - Parts: `tilt_trunnion_frame`, `camera_bridge`, `motor_bracket`, `elec_adapter_tray`, `led_bezel_bubble`.
  - Settings: `0.16–0.20 mm`, 5 walls, `40%` gyroid.

**Running total (Plates 01 + 05 + 07): ~215–245 g** *(leaves ~155–185 g on a 400 g spool).*

- [ ] **4. (Optional if spool weight allows) `3mf\Plate_08_Handset_Dock_Key_Guides.3mf`** (~170–217 g)
  - If your spool is closer to ~140 g, print only `Console.stl` + `Panel.stl` + `Handset_guide.stl` (~110 g).
  - Settings: `0.20 mm` (`0.16 mm` on guides/key/cap), 4–5 walls, `100%` on guides.
- [ ] **5. (Optional tiny leftover, ~15–20 g) `3mf\Plate_10_CONDITIONAL_Sensors_and_Cam.3mf`**
  - Delete unused variants in Bambu Studio! Print **only 1 Hall carrier pair** (`SENSM10` *or* `TO92`) + **1 camera mount** (`c270` *or* `5733`).

---

## 2. Sunday Queue — New 1 kg Roll (1,000 g)

- [ ] **`3mf\Plate_03_Pan_Housing.3mf`** (~420–484 g)
  - Settings: `0.20 mm`, 5 walls, `35%` gyroid, local support at dock port.
- [ ] **`3mf\Plate_04_Turntable.3mf`** (~320–380 g)
  - Settings: `0.20 mm`, 5 walls, `35%` gyroid, deck down.
- [ ] **`3mf\Plate_02_Base_Plate.3mf`** (~180–240 g)
  - Settings: `0.20 mm`, 5 walls, `35%` gyroid, no support.

> These 3 large plates use roughly **920–1,100 g** — check exact Bambu Studio grams before starting the 3rd plate!

---

## 3. Additional 1 kg Roll Queue (Order Before Finishing)

- [ ] **`3mf\Plate_06_Yoke_and_Covers.3mf`** (~280–313 g)
  - Parts: `yoke` + flat `bearing_cover` (`118×90×14.5`) + flat `servo_cover` (`118×90×3.0`).
  - Settings: `0.20 mm`, 5–6 walls, local support at yoke bearing/servo bosses.
  - *Note: If you upgrade tilt servo from `MG90S` to `MG996R`, hold `yoke` until its servo pocket is widened.*
- [ ] **`3mf\Plate_09_Table_Clamps_x2.3mf`** (~650–734 g)
  - Parts: 2× each **unmirrored** `Frame`, `Spindle`, `Nut`, `Shoe`.
  - Settings: `0.16–0.20 mm`, 6 walls, `70–100%` infill.
- [ ] **Remaining Plate 08 items** (if not printed on the weekend spool).

---

## 4. HOLD — Do Not Print Final Yet

- [ ] **`3mf\Plate_11_HOLD_Universal_Cradle_Trigger.3mf`** (~52 g)
  - Parts: `bubble_cradle_base.stl`, `bubble_cradle_jaw_L.stl`, `bubble_cradle_jaw_R.stl`, `trigger_mount_arm.stl`, `trigger_cam_finger.stl`.
  - Wait until you measure your bubble gun (`GUN_BODY_W`, `L`, `H`, `BOTTLE_DIA`, `BOTTLE_DROP`, balance point) and confirm a dedicated trigger micro-servo.

---

## 5. Individual STL Parts & Quantities Reference

### Fit-Test Coupons (`fit-test\`) — 1× each
- `6810_hub.stl`, `6810_seat.stl` (`6810-2RS` bearing fit)
- `pinion_shaft_coupon.stl` (NEMA 17 5 mm D-shaft + M3 nut/grub)
- `fastener_insert_coupon.stl` (M3 inserts, M2 self-tappers, Fgruh button-head pocket)
- `hall_pocket_coupon.stl` (`1.20 mm` dock wall, `6×3` magnet cup, `10.5 mm` cable bore)
- `sensm10_pocket_coupon.stl` (`SENS-M-10` breakout fit)
- `c270_clip_coupon.stl` (Logitech C270 clip width)
- `short_screw.stl` (clamp thread clearance)

### Ready to Print NOW (`stl\ready_print_now\`)
- **1× each:** `axle_spacer.stl`, `base_plate.stl`, `bearing_cover.stl`, `camera_bridge.stl`, `Console.stl`, `dock.stl`, `elec_adapter_tray.stl`, `Handset_guide.stl`, `key_cap.stl`, `led_bezel_bubble.stl`, `motor_bracket.stl`, `Panel.stl`, `pan_gear.stl`, `pan_housing.stl`, `pinion.stl`, `Reload_key.stl`, `servo_cover.stl`, `tilt_trunnion_frame.stl`, `turntable2.stl`, `V13_guide.stl`, `yoke.stl`
- **2× each (unmirrored):** `Frame_x2.stl`, `Nut_x2.stl`, `Shoe_x2.stl`, `Spindle_x2.stl`

### Conditional (`stl\conditional_sensors_cam\`)
- **Pick 1 Hall carrier pair (1× each):**
  - `dock_hall_carrier_SENSM10.stl` + `home_hall_carrier_SENSM10.stl`
  - *OR* `dock_hall_carrier_TO92.stl` + `home_hall_carrier_TO92.stl`
- **Pick 1 camera mount (1×):**
  - `camera_mount_c270.stl` *OR* `camera_mount_5733.stl`

### HOLD (`stl\hold_cradle_trigger\`)
- `bubble_cradle_base.stl` (1×), `bubble_cradle_jaw_L.stl` (1×), `bubble_cradle_jaw_R.stl` (1×), `trigger_mount_arm.stl` (1×), `trigger_cam_finger.stl` (1×)

---

## 6. Bambu Lab A1 — ELEGOO Rapid PETG Settings
- **Nozzle:** `235–245 °C` first layer / `235 °C` rest
- **Bed (Textured PEI):** `75–80 °C` (wash with warm dish soap & water; light glue stick optional as release layer)
- **Part Cooling Fan:** `0%` layers 1–3, `20–35%` normal (`40–50%` bridges/overhangs)
- **Speed / Flow:** Outer wall `60–80 mm/s` (`40 mm/s` for gears), max volumetric flow `10–12 mm³/s`, retraction `0.8 mm @ 35 mm/s`
- **Filament Prep:** Dry PETG at `60–65 °C` for `4–6 h` if stringy, especially before `Plate_01` and `Plate_05` (`0.12 mm` gears)
