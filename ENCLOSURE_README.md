# Parametric Pi 4 timelapse enclosure

`enclosure.scad` is an original, text-parametric OpenSCAD design for a Raspberry Pi 4 and either relay board. It does not include or derive from SolidCraft proprietary source.

## Variants and defaults

The default `relay_variant=0` uses a conservative **70 x 40 x 24 mm** ARCELI relay envelope. `relay_variant=1` uses **52 x 30 x 16 mm** for the silent PC817 board from Amazon listing B0HNKJWRJH. `terminal_pitch` is 5.08 mm and 3.50 mm respectively. Verify these values against the received boards before printing.

Pi clearance is 3 mm around an 86 x 57 x 18 mm board envelope. Walls are 3 mm, with 3 mm bottom and lid. The design leaves 8 mm above the taller board and provides separate standoff patterns. Relay terminal access is a full-height screwdriver opening. Openings cover USB camera cable access, Ethernet, USB/power, and a GPIO cable exit. Lid slots provide passive ventilation.

## STL generation

Install OpenSCAD, then run from this directory:

```sh
openscad -o enclosure-arceli.stl -D 'relay_variant=0' -D 'part="base"' enclosure.scad
openscad -o lid-arceli.stl -D 'relay_variant=0' -D 'part="lid"' enclosure.scad
openscad -o enclosure-pc817.stl -D 'relay_variant=1' -D 'part="base"' enclosure.scad
openscad -o lid-pc817.stl -D 'relay_variant=1' -D 'part="lid"' enclosure.scad
```

## Printing and fit checklist

- Print the base upright on its bottom face and the lid flat. Both orientations are support-free with 0.2 mm layers, 3 walls, and 25% infill.
- Dry-fit the Pi using M2.5 screws and the relay using M3 screws or heat-set inserts. Keep screw heads below the board underside.
- Confirm camera cable bend radius, Ethernet latch clearance, USB and USB-C power plug insertion, and GPIO cable strain relief.
- Confirm every relay terminal can be reached by a screwdriver and that wire insulation clears the terminal cover.
- Check terminal pitch and polarity markings on the actual ARCELI or PC817 board before wiring.
- Check fanless airflow and ensure slots are not blocked by a mounting surface.
- If a board exceeds its envelope, increase `relay_xy`, `relay_h`, or `pcb_clear` before regenerating both base and lid.

Existing commercial enclosure assets may be used as visual references only. This source is independently authored.
