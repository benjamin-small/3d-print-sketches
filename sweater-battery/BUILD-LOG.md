# Sweater LED battery holder build log

## 2026-12-19 · Design and printing

The replacement had to hold two CR2032 cells and reuse the sweater’s slide
switch. The final shell measures 62 × 34 × 8.6 mm. A removable lid carries
the metal bridge so both output wires stay in the tray during battery changes.
Four insulating rings separate the metal strips from the cell rims.

| Revision | Switch pocket, along the end × inward × height | Change |
|---|---|---|
| 1 | 11.4 × 5 × 5 mm | Allowed room for an unmeasured switch and shims. |
| 2 | 9 × 4.2 × 4.2 mm | Added rear stops for the measured 8.5 × 3.55 × 3.75 mm body. The lid and rings stayed the same. |

The [fit sample](print-files/switch-fit.3mf) reproduces the switch end of the
revision 2 tray. The printer finished all 33 layers and the original switch
fit the sample snugly. The [full plate](print-files/sweater-v2.3mf) used that
same pocket and included the tray, lid and four rings.

Both jobs used green PETG Basic on a Bambu Lab H3C with a 0.4 mm nozzle,
textured PEI plate and 0.20 mm layers. Bambu Studio showed these estimates
when the jobs were sent. The [reference slices](slicing.json) were run separately.

| Job | Time estimate | Filament estimate |
|---|---:|---:|
| Switch fit sample | 13 min 8 s | 0.57 g |
| Complete housing | 32 min 17 s | 12.77 g |

## 2026-12-20 · Build complete

The owner reported the project complete. The switch fit was confirmed
directly. No voltage reading, contact pressure measurement or wear test was
recorded. For a repeat build, check the original pack’s series connection and
output polarity before connecting the LEDs.

The [assembly guide](README.md) specifies six 2 × 6 mm Phillips pan-head
self-tapping screws for plastic, two 3 × 17 mm contact strips and one
3 × 29 mm lid strip. The [wiring drawing](assembly.png) shows strip placement
and cell orientation.
