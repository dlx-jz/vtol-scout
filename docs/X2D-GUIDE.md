# VTOL Scout rev G on a Bambu Lab X2D

> Checked on the computer only. Nothing here has been sliced or printed yet.

The airframe is unchanged. Parts that were cut in half for a 220 mm bed now print whole: **53 files instead of 73**, plus the camera gauge. Files: [`rev-G/models/vtol-scout-rev-G-parts-x2d.zip`](../rev-G/models/vtol-scout-rev-G-parts-x2d.zip).

| Part | 220 mm printer | X2D |
|---|---|---|
| Centre wing and wing panels 1 to 7 | 30 halves | 15 whole panels |
| Winglets | 4 halves | 2 whole |
| Upper fins | 4 halves | 2 whole |
| Roof hatch | 2 halves | 1 whole |
| Boom saddles | 4 halves | 4 halves, too long to print whole |

That removes 20 glue lines, including the one along every wing panel, and the alignment pins that went with them.

## How they fit

- Stand wing panels on a cut end and turn them about 45 degrees. They need a 230 mm square and are up to 210 mm tall.
- The hatch needs a 242 mm square, so print it with the main nozzle only.
- Wings, tail and fins are solid shapes: slice with 1-2 walls and about 3-5% gyroid infill.

## Printing on the X2D

- Start from Bambu Studio's own profile for your exact filament. We have not tested any settings, so we list none.
- Use the heated chamber for ASA and ABS. Leave it off for PLA and LW-PLA, and follow the filament maker for PETG.
- The full 256 x 256 x 260 mm is for the main nozzle on its own. With both nozzles the width drops to about 235 mm.

## Build it yourself

```
cd rev-G/cad
PRINTER=x2d python build.py
PRINTER=x2d python check.py hit
PRINTER=x2d python export.py parts
```

Without `PRINTER=x2d` you get the standard 220 mm version, unchanged.
