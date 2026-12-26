# V13-bubble Camera-Tracking Turret — Build, Compatibility & Physics Report

> **Important scope & safety note:** This revision adapts V13 (`https://github.com/louzhang15/Turret`, branch `main`, commit `949cbfdf329c033254d94f134fdec980e19a00fb`) for your confirmed ABRA/Amazon hardware and a **universal, adjustable, removable parametric bubble-gun cradle**.
> - **NO bubble-gun physical dimensions or loaded weights have been invented as verified facts.** The cyan bubble gun shown in renders and the 3D viewer is a *nominal unverified placeholder*.
> - **Manual trigger only:** The optional removable mechanical trigger actuator is controlled strictly by the **joystick button (`D8`)**. The camera is strictly for tracking and virtual scoring — it never fires automatically.
> - **Review the interactive 3D assembly first** (`viewer/V13-bubble-assembly.html`) before finalizing or printing the HOLD cradle and trigger parts.

---

## 1. Interactive 3D Viewers & SolidCraft Renders

- **Full Interactive Turret Assembly (100% offline, zero CDN):** [`viewer/V13-bubble-assembly.html`](viewer/V13-bubble-assembly.html) (54 parts)
  - Includes a **semi-transparent cyan `Bubble Gun (Placeholder)` toggle** (`opacity = 0.32`), a dedicated **`HOLD Cradle/Trigger` toggle**, a **Hardware toggle**, a **0–100% Exploded Assembly slider**, **Iso / Front / Side / Underside** presets, and a **Mid-X / Mid-Z Cutaway plane toggle**.
- **Handset Controller (100% offline):** [`viewer/V13-handset.html`](viewer/V13-handset.html) (5 parts)
- **Editable Parametric CAD & STEPs:** [`cad/V13_bubble.step`](cad/V13_bubble.step) (55 solids), [`cad/Handset.step`](cad/Handset.step) (5 solids), [`cad/axle_spacer.step`](cad/axle_spacer.step) (1 solid), and [`cad/build/`](cad/build/) (CadQuery 2.7 Python sources; see [`cad/build/README.txt`](cad/build/README.txt)).

### Verified SolidCraft Live Desktop Renders (`V13_bubble_inspect`, OCCT 7.8)

| Isometric Overview | Side Profile | Front Profile |
|---|---|---|
| ![Iso](images/iso.png) | ![Front](images/front.png) | ![Side](images/side.png) |

| Closeup: Trunnion, Bridge, C270, Cradle & Trigger | Tilt Section (Y=0: MG90S / 608ZZ / M8x35 / Bottle Bay) | Pan Gear-Train Section (X=0) |
|---|---|---|
| ![Closeup](images/closeup_cradle_c270.png) | ![Tilt Section](images/section_tilt_xz.png) | ![Pan Section](images/section_pan_yz.png) |

| Open Base Electronics Bay (bottom, `base_plate` hidden) | Underside Closed (`base_plate` + clamps) |
|---|---|
| ![Electronics Bay](images/electronics_bay_bottom.png) | ![Bottom](images/bottom.png) |

---

## 2. Verification Summary (Real Geometry & Solver Checks)

| Check | Tool / Method | Result |
|---|---|---|
| SolidCraft B-Rep Interference (`V13_bubble.step`, 55 bodies, `Table_reference` hidden) | SolidCraft Live Desktop (`inspect.interference`, OCCT 7.8, 25 new/modified bodies vs `*`) | **PASS — 0 interferences** (`76` candidates, `48` cleared, `28` intersected, `0` unchecked, `budget_exceeded: false`) |
| Full 55-solid Static Interference Check | `manifold3d` (`verification/bubble_verify.py`) | **PASS — 0 hard structural overlaps** |
| Tilt Sweep (`-20°` to `+30°`, step `2.5°`) | `manifold3d` | **PASS — 0 collisions** (`25.59 mm` min hardware clearance above yoke floor `Z=22`; `10.78 mm` min placeholder bottle clearance) |
| Pan Sweep (`-145°` to `+145°`, step `5°`) | `manifold3d` (coupled `pan_gear↔pinion` mesh excluded from rigid check) | **PASS — 0 collisions** |
| Magnetic Reload Key Extraction (`0..80 mm`) | `manifold3d` | **PASS — clears dock, `dock_hall_carrier_SENSM10`, and `SENS-M-10` module** |
| Hall Sensor Clearances | `manifold3d` | **PASS — D6 gap `1.00 mm` below `pan_gear`; D12 blind wall `1.20 mm`** |
| Alternate Carriers & Camera Mount | `manifold3d` (`dock_hall_carrier_TO92`, `home_hall_carrier_TO92`, `camera_mount_5733`) | **PASS — 0 collisions** |
| All 44 Exported STLs + 8 Fit Coupons | `trimesh` | **PASS — 44/44 watertight, `zmin ≈ 0.00 mm`, fit `≤256 mm` Bambu Lab A1** |
| Flat Cover Print Orientations | `trimesh` | **PASS — `bearing_cover.stl` `118×90×14.5 mm`, `servo_cover.stl` `118×90×3.0 mm`, `zmin=0.0`** |
| 11 Bambu Lab A1 `.3mf` Plates | `trimesh` re-import + XML check | **PASS — 11/11 `unit="millimeter"`, zero XY overlap, all `≤256 mm`** |

> Note: Full raw logs are saved in [`verification/bubble_verify.json`](verification/bubble_verify.json), [`verification/solidcraft_interference.json`](verification/solidcraft_interference.json), and [`verification/physics_bubble_mujoco.json`](verification/physics_bubble_mujoco.json).

---

## 3. Data Provenance: Confirmed vs Nominal Placeholder vs Simulated

| Category | Items |
|---|---|
| **Confirmed Purchased / Datasheet** | ABRA: `1× MG90S`, `ARD-NANO`, `GK-AMO-AJOY`, `1N5822`, `LED-5R`, `DC-1203-2.1` (12 V 3 A), `CON-DC-PJ-2.1`, `BRD-7X9-DS-BK` (70×90 mm), `965-POLOLU`, `4× FH-1X20`, `CT-105-BLACK`, resistors (`4×10 kΩ`, `1 kΩ`, `470 Ω`), caps (`100 µF 25V`, `220 µF 25V`, `2× CM104 100 nF`). Amazon: `STEPPERONLINE 17HE15-1504S` (42×42×38 mm, 1.5 A, 42 N·cm, 5 mm D-shaft), `METALLIXITY 6810-2RS` (50×65×7 mm), `2× uxcell 608ZZ` (8×22×7 mm), `Fgruh` M3 button screws/nuts/washers (1,255 pcs), `Zmbroll` M2 self-tappers (480 pcs), Gorilla 5-min epoxy, `2× 1 kg ELEGOO Rapid PETG` black, M3 heat-set inserts, jumpers & tools. Frozen V13 geometry: `128 mm` bare yoke gap, `123 mm` servo-to-bearing gap, pivot `Z=108 mm`, floor `Z=22 mm`. |
| **Nominal / Unconfirmed Placeholders** | Bubble gun body/bottle/grip (`58×165×50 mm`, `Ø52×50 mm` bottle, **NOT measured**); `SENS-M-10` Hall breakout (`32×14×10 mm` nominal, exact PCB rev unconfirmed); `TMC2209` driver & `RECOM R-78K5.0-2.0` exact board revisions; **Logitech C270** (`72.91×31.91×66.64 mm`, `75 g`, USB-A — purchase unconfirmed); dedicated trigger micro-servo (`hw_trigger_servo_HOLD` — not purchased); 2 mm protective rubber pads. |
| **Simulated (NOT Physical Tests)** | MuJoCo 3.17.0 dynamic/static torque matrix, CG-shift sweep, overturning-moment SF, Lewis gear bending stress, printed mass estimates. |
| **Missing / Unconfirmed Hardware (7 Items)** | 1) `2× 6×3 mm N52` magnets, 2) `16 mm` NO momentary button, 3) `MINI` blade fuse holder & `2 A` fuses, 4) inline power switch, 5) `M8×35 mm` axle bolt + washer + nylon locknut, 6) `M3×6 mm` grub screw (pinion flat), 7) dedicated trigger micro-servo/actuator. |
| **Still Requires Physical Bench Testing** | Actual bubble gun caliper measurements & loaded/empty scale weight & balance point; `SENS-M-10` digital pull-up/polarity verification (3.3/5 V active-low) and exact trigger distance vs `6×3 N52` magnet; `17HE15-1504S` D-shaft fit (`pinion_shaft_coupon.stl`); `6810-2RS` press/slip fit (`6810_hub`/`6810_seat`); `TMC2209 Vref` tuning to `0.75–1.0 A RMS`; real cable-harness drag torque across pan/tilt limits; trigger stroke & bottle splash protection. |

---

## 4. Print NOW vs Conditional vs HOLD Schedule & Bambu Lab A1 Settings

| Plate `.3mf` | Status | Parts | Max Z | Solid Vol | Est. PETG* | Recommended Layer / Walls / Infill |
|---|---|---:|---:|---:|---:|---|
| `Plate_01_Fit_Tests_PRINT_FIRST.3mf` | **PRINT NOW** | 9 | 38.0 mm | 53.7 cm³ | ~58 g | 8 coupons + `axle_spacer` (0.20 mm, 5 walls, no support; sand spacer to 1.00 mm) |
| `Plate_02_Base_Plate.3mf` | **PRINT NOW** | 1 | 13.0 mm | 222.1 cm³ | ~240 g | 0.20 mm, 5 walls, 35% gyroid, no support |
| `Plate_03_Pan_Housing.3mf` | **PRINT NOW** | 1 | 95.0 mm | 448.0 cm³ | ~484 g | 0.20 mm, 5 walls, 35% gyroid, local support at dock port |
| `Plate_04_Turntable.3mf` | **PRINT NOW** | 1 | 33.0 mm | 351.9 cm³ | ~380 g | 0.20 mm, 5 walls, 35% gyroid, deck down |
| `Plate_05_Gears_0p12mm.3mf` | **PRINT NOW** | 2 | 18.0 mm | 25.4 cm³ | ~27 g | **0.12 mm**, 5 walls, **100% infill**, 0.15 mm elephant-foot comp |
| `Plate_06_Yoke_and_Covers.3mf` | **PRINT NOW** | 3 | 118.0 mm | 290.4 cm³ | ~313 g | 0.20 mm, 5–6 walls (yoke); covers print **flat** (`118×90`), local support at yoke bosses |
| `Plate_07_Trunnion_Bridge_Bracket_Tray.3mf` | **PRINT NOW** | 5 | 68.0 mm | 141.9 cm³ | ~153 g | 0.16–0.20 mm, 5 walls, 40% gyroid (trunnion/bridge/bracket/tray) |
| `Plate_08_Handset_Dock_Key_Guides.3mf` | **PRINT NOW** | 7 | 48.0 mm | 200.6 cm³ | ~217 g | 0.20 mm (`0.16 mm` guides/key/cap), 4–5 walls, 100% guides |
| `Plate_09_Table_Clamps_x2.3mf` | **PRINT NOW** | 8 | 101.0 mm | 680.1 cm³ | ~734 g | 0.16–0.20 mm, 6 walls, 70–100% infill (both unmirrored copies) |
| `Plate_10_CONDITIONAL_Sensors_and_Cam.3mf` | **CONDITIONAL** | 6 | 26.0 mm | 29.4 cm³ | ~32 g | Print **ONLY** the Hall carrier (`SENSM10` vs `TO92`) & camera mount (`c270` vs `5733`) matching confirmed parts |
| `Plate_11_HOLD_Universal_Cradle_Trigger.3mf` | **HOLD** | 5 | 30.9 mm | 48.5 cm³ | ~52 g | **HOLD:** Print final only after measuring your bubble gun & confirming trigger servo |

> **⚠️ Filament Budget Warning (ELEGOO Rapid PETG Black):**
> - You confirmed **2 × 1 kg rolls = 2,000 g**.
> - Conservative upper-bound estimate (`solid_vol × 1.27 × 0.85`): **~2,606 g PRINT NOW / ~2,690 g ALL** (real 35% gyroid slicing in Bambu Studio with supports typically lands around **~2.1–2.4 kg**, *still exceeding 2 kg*).
> - **Recommendation:** **Print Plate 01 (fit tests, ~58 g) + Plates 02–08 first**, check exact filament grams in Bambu Studio before slicing `Plate_09_Table_Clamps_x2.3mf`, and **order a 3rd 1 kg roll of ELEGOO Rapid PETG Black** to avoid running short mid-clamp!

### Bambu Lab A1 (Textured PEI, 0.4 mm Nozzle) — ELEGOO Rapid PETG Settings
- **Nozzle / Bed:** `235–245 °C` first layer / `235 °C` rest · `75–80 °C` Textured PEI (clean with warm soap & water; glue stick optional release film).
- **Cooling:** Part fan `0%` layers 1–3, `20–35%` normal (`40–50%` bridges/overhangs).
- **Speed / Flow:** Outer wall `60–80 mm/s` (gears `40 mm/s`), volumetric flow cap `10–12 mm³/s`, retraction `0.8 mm @ 35 mm/s`.
- **Dry Filament:** Dry PETG (`60–65 °C`, 4–6 h) if stringy — especially before `Plate_05_Gears_0p12mm.3mf` and `Plate_01` coupons.

---

## 5. ABRA + Amazon Electrical Compatibility Matrix

| Component | Compatibility Status | Key Engineering Action / Warning |
|---|---|---|
| `SENS-M-10` Hall breakout (`D6`, `D12`) | **CONDITIONAL (check PCB rev)** | Must output **digital open-collector / push-pull active-low** matching `INPUT_PULLUP` on `D6` & `D12`. Test with a magnet & multimeter on 5 V before installing. **Analog `A1302` is electrically incompatible.** |
| `TMC2209` Stepper Driver + `17HE15-1504S` (1.5 A rated) | **COMPATIBLE w/ MANDATORY CURRENT CAP** | **Cap RMS current to `0.75–1.0 A RMS` via `Vref` (or UART)!** Per Lewis gear bending (`z=12/48, m=1.26, b=8.0, PETG`), normal tracking is `1.61 MPa` (SF `7.47×`), `0.75 A` stall is `11.25 MPa` (SF **`1.07×`**), while `1.50 A` rated stall is `22.50 MPa` (SF **`0.53×`** — tooth snap risk!). Check your exact driver PCB revision's `R_sense` (often `0.11 Ω` on BigTreeTech/Fysetc) before calculating `Vref`. |
| `RECOM R-78K5.0-2.0` (`5 V, 2 A`) | **OK FOR `1× MG90S`, UNDERSIZED FOR `MG996R`/DUAL SERVOS** | Enough for `ARD-NANO` + Hall sensors + `LED-5R` + `1× MG90S` (~0.7 A stall). **NOT sufficient** if upgrading tilt to **`MG996R` (~2.5 A stall)** or adding a trigger servo! Install a **dedicated `5–6 V, 3–5 A` buck converter** (LM2596-XL / pololu / UBEC up to `45×23×16 mm`) inside the universal **`elec_adapter_tray`** (`48×44 mm`) with common GND. |
| `DC-1203-2.1` (12 V 3 A) + `CON-DC-PJ-2.1` + `1N5822` | **COMPATIBLE** | Wire `12 V` → inline switch (unconfirmed) → **`2 A` MINI blade fuse** (unconfirmed) → **`1N5822` Schottky** reverse-polarity diode → `100 µF / 220 µF 25 V` bulk caps near `TMC2209` `VM`. |
| `LED-5R` (`D5`) & `MG90S` (`D9`) | **COMPATIBLE** | Use `470 Ω` series resistor on `D5` → `LED-5R`. Use `1 kΩ` series protection resistor on `D9` servo signal. |
| `GK-AMO-AJOY` (`A1/A2`, `D8`) | **COMPATIBLE** | Verify `5 V` VCC and `GND`; joystick button connects to `D8` (`INPUT_PULLUP`). |
| `Fgruh` M3 Button-Head Assortment (1,255 pcs) | **COMPATIBLE** | Motor bracket recess (`Ø6.5×2.1`) **requires** button heads (`≤Ø5.7×1.65`). All flat M3 locations and `base_plate` (`Ø6.4×3.0`) also accept Fgruh buttons. Only `M3×6` grub, `M2` self-tappers, and `M8×35` bolt/nut are non-interchangeable. |
| **Logitech C270** (USB-A, 75 g) | **CONDITIONAL (unconfirmed purchase)** | Connects directly to host PC (NOT Arduino). Verify USB cable strain relief out the rear notch of `camera_mount_c270`. |

---

## 6. Manual-Only Trigger Actuator Wiring & Firmware Snippet (`D8` → `D10`)

> **Safety Rule:** The trigger servo **only moves when you physically press joystick button `D8`**. The camera/vision script strictly tracks and scores and has **zero trigger authority**.

- **Power:** Do **NOT** power an extra trigger servo from the Arduino `5 V` pin or share a `2 A` regulator with an `MG996R`. Use a **dedicated `5–6 V, 3–5 A` buck** inside `elec_adapter_tray`, sharing **common `GND`** with `ARD-NANO`.
- **Signal:** Connect trigger servo signal through a **`1 kΩ` series resistor** to **`D10`**.
- **Reference Arduino snippet (add to `controller_v10.ino` only AFTER acquiring & calibrating the trigger servo):**

```cpp
// MANUAL-ONLY trigger servo (unpurchased HOLD hardware).
// Camera tracking & scoring NEVER calls triggerServo.write().
#include <Servo.h>
const uint8_t PIN_TRIGGER_BTN   = 8;   // Existing joystick button (INPUT_PULLUP)
const uint8_t PIN_TRIGGER_SERVO = 10;  // Dedicated manual trigger servo (via 1k ohm)
const int TRIG_REST_DEG  = 90;         // Bench-calibrate before attaching finger!
const int TRIG_PRESS_DEG = 60;         // ~12 mm stroke onto bubble gun trigger
Servo triggerServo;

void setupTrigger() {
  pinMode(PIN_TRIGGER_BTN, INPUT_PULLUP);
  triggerServo.attach(PIN_TRIGGER_SERVO);
  triggerServo.write(TRIG_REST_DEG);
}

void updateManualTrigger() {
  static bool lastPressed = false;
  static unsigned long lastChangeMs = 0;
  bool pressed = (digitalRead(PIN_TRIGGER_BTN) == LOW);
  if (pressed != lastPressed && (millis() - lastChangeMs) > 25) {
    lastChangeMs = millis();
    lastPressed = pressed;
    triggerServo.write(pressed ? TRIG_PRESS_DEG : TRIG_REST_DEG);
  }
}
```

---

## 7. MuJoCo 3.17.0 Physics & Emptying-Bottle CG-Shift Torque Matrix

**Simulated from real V13-bubble CAD masses & full 3×3 inertia tensors** (`verification/physics_bubble_mujoco.py`, `verification/v13_bubble.xml`). *All values are simulated estimates, NOT physical bench measurements.*

- **Pan stage (excl. tilting payload):** `602.6 g`
- **Empty tilting payload w/ Logitech C270 (`75 g`):** **`259.6 g`**, CG = **`(+2.06, -4.74, +18.88) mm`** relative to pivot `(0, 0, 108)`
- **Empty tilting payload w/ Adafruit 5733 (`15 g`):** **`199.6 g`**
- **Actuator stall limits evaluated:**
  - `1× MG90S` (purchased, 5 V): `1.8 kgf·cm` (`0.1765 N·m`)
  - `MG996R` (upgrade #1, conservative 5 V): `8.5 kgf·cm` (`0.8336 N·m`; `10 kgf·cm` @ 6 V)
  - `DS3218` (upgrade #2, conservative 5 V): `18.0 kgf·cm` (`1.7652 N·m`; `20 kgf·cm` @ 6 V)
  - Pan stepper `17HE15-1504S` @ `0.75 A RMS` (4:1 gear, 80% eff): `0.67 N·m`
- **Empirical drag allowances included:** tilt `0.56 kgf·cm` (`0.0549 N·m`), pan `0.080 N·m`.

### Full 2D Sweep: Logitech C270 (`75 g`) × Bubble-Gun Mass × Emptying-Bottle `ΔY_cg`

| Gun Mass | `ΔY_cg` | Total Tilt Mass | Stat Peak (kgf·cm) | Dyn Peak (kgf·cm) | `MG90S` SF (dyn) | `MG996R` 5V SF (dyn) | `DS3218` 5V SF (dyn) | Pan `0.75 A` SF | Clamp SF |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 g | -15 mm | 264.6 g | 0.81 | 1.43 | 1.26x | 5.94x | 12.58x | 5.14x | 119.9x |
| 0 g | +0 mm | 264.6 g | 0.81 | 1.43 | 1.26x | 5.94x | 12.58x | 5.14x | 119.9x |
| 0 g | +10 mm | 264.6 g | 0.81 | 1.43 | 1.26x | 5.94x | 12.58x | 5.14x | 119.9x |
| 0 g | +20 mm | 264.6 g | 0.81 | 1.43 | 1.26x | 5.94x | 12.58x | 5.14x | 119.9x |
| 0 g | +30 mm | 264.6 g | 0.81 | 1.43 | 1.26x | 5.94x | 12.58x | 5.14x | 119.9x |
| 150 g | -15 mm | 414.6 g | 0.90 | 1.65 | 1.09x | 5.16x | 10.92x | 5.14x | 103.7x |
| 150 g | +0 mm | 414.6 g | 0.88 | 1.43 | 1.26x | 5.96x | 12.63x | 5.14x | 103.5x |
| 150 g | +10 mm | 414.6 g | 0.90 | 1.28 | 1.41x | 6.66x | 14.09x | 5.14x | 103.5x |
| 150 g | +20 mm | 414.6 g | 0.91 | 1.13 | 1.59x | 7.53x | 15.94x | 5.14x | 103.4x |
| 150 g | +30 mm | 414.6 g | 0.93 | 1.28 | 1.41x | 6.64x | 14.07x | 5.14x | 90.8x |
| 250 g | -15 mm | 514.6 g | 1.05 | 1.79 | 1.00x | 4.74x | 10.04x | 5.14x | 95.1x |
| 250 g | +0 mm | 514.6 g | 0.90 | 1.42 | 1.27x | 5.98x | 12.66x | 5.14x | 94.9x |
| 250 g | +10 mm | 514.6 g | 0.92 | 1.18 | 1.53x | 7.23x | 15.32x | 5.14x | 94.8x |
| 250 g | +20 mm | 514.6 g | 0.95 | 1.35 | 1.34x | 6.31x | 13.36x | 5.14x | 80.5x |
| 250 g | +30 mm | 514.6 g | 1.20 | 1.60 | 1.12x | 5.30x | 11.23x | 5.14x | 68.1x |
| 350 g | -15 mm | 614.6 g | 1.20 | 1.94 | **0.93x** | 4.39x | 9.29x | 5.14x | 87.8x |
| 350 g | +0 mm | 614.6 g | 0.91 | 1.42 | 1.27x | 5.99x | 12.69x | 5.14x | 87.6x |
| 350 g | +10 mm | 614.6 g | 0.93 | 1.22 | 1.48x | 6.98x | 14.79x | 5.14x | 82.8x |
| 350 g | +20 mm | 614.6 g | 1.15 | 1.57 | 1.14x | 5.40x | 11.44x | 5.14x | 65.7x |
| 350 g | +30 mm | 614.6 g | 1.50 | 1.94 | **0.93x** | 4.39x | 9.30x | 5.14x | 54.4x |
| 450 g | -15 mm | 714.6 g | 1.35 | 2.08 | **0.86x** | 4.08x | 8.64x | 5.14x | 81.6x |
| 450 g | +0 mm | 714.6 g | 0.92 | 1.42 | 1.27x | 6.01x | 12.72x | 5.14x | 81.4x |
| 450 g | +10 mm | 714.6 g | 0.94 | 1.34 | 1.34x | 6.32x | 13.38x | 5.14x | 71.5x |
| 450 g | +20 mm | 714.6 g | 1.35 | 1.80 | 1.00x | 4.71x | 9.97x | 5.14x | 55.4x |
| 450 g | +30 mm | 714.6 g | 1.81 | 2.27 | **0.79x** | **3.74x** | 7.93x | 5.14x | 45.2x |

### Logitech C270 (`75 g`) vs Adafruit 5733 (`15 g`) Spot Check

| Camera | Gun Mass | `ΔY_cg` | Dyn Peak (kgf·cm) | `MG90S` SF (dyn) | `MG996R` 5V SF (dyn) |
|---|---:|---:|---:|---:|---:|
| Adafruit 5733 (`15 g`) | 0 g | +0 mm | 1.50 | 1.20x | 5.67x |
| Adafruit 5733 (`15 g`) | 250 g | +0 mm | 1.49 | 1.21x | 5.70x |
| Adafruit 5733 (`15 g`) | 250 g | +20 mm | 1.36 | 1.33x | 6.26x |
| Adafruit 5733 (`15 g`) | 450 g | +20 mm | 1.79 | 1.00x | 4.74x |

### Quantitative Actuator Recommendation
- **Purchased `1× MG90S` (`1.8 kgf·cm`):** Safe **only for bench testing the empty trunnion or very light (<150 g) carefully balanced loads** (`SF 1.26–1.59×`, still below a `2.0×` dynamic margin). As soon as a bubble bottle empties (`ΔY_cg` shifts `−15` or `+30 mm`) on a `350–450 g` gun, **`MG90S` drops to `SF 0.79–0.93×` and stalls**.
- **Recommended Upgrade: `MG996R` (`8.5–10 kgf·cm`, metal gear) + dedicated `5–6 V, 3–5 A` buck converter** → delivers **`3.74×–7.53×` dynamic SF** across every tested bubble-gun mass & CG shift up to `450 g`. (Note: upgrading to `MG996R` requires widening the left yoke servo pocket — we can generate that updated `yoke` variant in one step once you weigh your loaded bubble gun!)

---

## 8. How to Customize the Parametric Cradle & What We Need From You

Edit the top-level constants in [`cad/build/cradle_parametric.py`](cad/build/cradle_parametric.py) (and `BRIDGE_Z` in [`cad/build/bubble_head.py`](cad/build/bubble_head.py)), then re-run `make_bubble.py`:

- `GUN_BODY_W` (`58.0` mm) — width across the jaw clamping zone (jaws adjust across `40..96 mm`!)
- `GUN_BODY_L` (`165.0` mm) — overall gun length
- `GUN_BODY_H` (`50.0` mm) — height from cradle floor to gun top (`BRIDGE_Z = 152.0` mm leaves headroom above `Z = 138` mm)
- `BOTTLE_DIA` (`52.0` mm) — bottle outer diameter (cradle center cutout fits up to `Ø72 mm`!)
- `BOTTLE_DROP` (`50.0` mm) — bottle drop below cradle top (`Z = 83` mm; verify clearance above yoke floor `Z = 22` mm!)
- `PAD_THICK` (`2.0` mm) — recessed EPDM/rubber pad thickness per jaw
- `CG_SHIFT_Y` (`0.0` mm) — fore/aft balance shift (`-25..+25 mm` on lower trunnion slots)

### Photos & Measurements Needed to Finalize the Cradle & Sensors
1. **Bubble gun:** 3 photos (side, front, bottom with bottle/battery door visible) next to a ruler, plus **loaded weight** (batteries + full bottle) and **empty-bottle weight**, trigger travel (mm), and balance point (finger balance under body).
2. **ABRA electronics:** Close-up photo of both **`SENS-M-10`** boards (front + back), **`TMC2209`** driver PCB (front + back showing sense resistors), and **`RECOM R-78K5.0-2.0`** regulator.
3. **Confirmation on the 7 missing hardware items** (`6×3 N52` magnets, `16 mm` NO button, MINI fuse/holder, inline switch, `M8×35` bolt/washer/locknut, `M3×6` grub screw, trigger servo) and whether you ordered the **Logitech C270**.
