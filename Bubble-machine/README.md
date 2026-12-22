# Card-following bubble machine

A round tabletop bubble machine that turns its head to follow a printed card and blows bubbles toward it. The bubbles stop when the card is out of view.

![CAD render of the bubble machine. A round green head with two eyes and a wide orange mouth sits between two arms on a round grey base.](images/bubble-machine.png)

**[Parts list](PARTS.md)** · [3D assembly (STEP)](Bubble-machine.step) · [Print plates (3MF)](print/) · [STL files](stl/)

**Build status:** this is a CAD design. Nothing has been printed, wired or powered. The ESP32 code and the wiring diagram are not written yet. Have someone qualified check the design before you use it.

## How it is meant to work

1. The left eye holds a USB camera. A laptop looks for [printed marker 7](../V13/scoring/marker-7.svg), the same card that V13 uses.
2. The base turns up to 145° each way, and the head tilts up to 15° up or down to keep the card in view.
3. A small motor turns a wheel with 8 rings through a soap tray that holds about 40 ml.
4. A 30 mm fan blows through the ring at the top of the wheel, and the bubbles leave through the mouth.
5. The right eye is a status light.

It follows only the printed card. It does not look for people or animals.

## Size

| | |
| --- | --- |
| Width | 194 mm |
| Height | 252 mm |
| Base | 180 mm across |
| Pan drive | NEMA 17 stepper, 17 to 68 tooth gears |
| Tilt drive | MG996R servo |
| Filament | About 950 g of PETG, plus supports |

## Print it

The five plates in [print](print/) are laid out for a 256 mm bed and hold every printed part. Print [Printed-bearing-rings.3mf](print/Printed-bearing-rings.3mf) as well if you do not have the two ball bearings.

If you use the STL files, print one of each and two of `eye_bezel.stl`. Measure your parts before you print, because some module sizes in the CAD come from store listings.

The bubble module (tray, wheel, fan and motor) slides out of the back of the head for cleaning. Unplug the machine before you fill or clean it.

## What was checked

- All 49 bodies fit together with no overlaps in CAD.
- Pan, tilt, wheel and fan were each moved alone through their travel with no overlaps found. They were not checked moving together.
- The printed rings fit in place of both bearings.

Strength, soap leaks, tipping, bubble quality and ring wear have not been checked.

## Edit it

[source](source/) holds the CAD as Partdown text files, the format used by the 3D Builds artifact in Claude. Most other CAD programs can open the STEP file.
