# Sweater LED battery holder · revision 2

[Switch fit sample](print-files/switch-fit.3mf) · [Print plate](print-files/sweater-v2.3mf) · [Assembly drawing](assembly.png) · [Slice results](slicing.json) · [Build log](BUILD-LOG.md)

**The original 3.75 × 3.55 × 8.5 mm switch fit the printed revision 2 sample.** The long side runs along the case end with the slider facing out. The two short axes can swap. The lid and rings are unchanged from revision 1. If you printed the first version, only the tray needs replacing.

**Check the original wiring.** The cells are confirmed CR2032s. The opposite faces and apparent common strip suggest a **series connection, nominally 6 V**, which still needs verification. Never pry, drill, cut or heat a housing with cells inside.

1. Photograph the old orientation and label both sweater wires. If you can safely access the old output leads, measure across them on **DC volts** with the switch on. Record which lead is positive. Keep the probe tips apart. Never put a meter in current mode across a battery.
2. Remove the cells and check both codes. Trace the old metal link or use continuity mode on the **empty** holder. It should connect one cell's positive to the other's negative. A voltage reading alone can be misleading with flat cells.
3. Proceed only if the original uses that series connection and the same cells. If you find a 3 V circuit, a different cell size, or an unidentified circuit, stop before powering it. Retain the sweater's original resistors, controller and connector. This housing adds no current limiting.

![Tray wiring, lid strip and cell orientation](assembly.png)

## Parts and fit

- Print the model-only 3MF at 100% in mm. It includes **one tray, one lid and four rings**. For STL printing, make four copies of the insulator. Keep the open faces up. Remove strings, check the thin rings for holes and discard any cracked or warped parts.
- The assembled shell measures **62 × 34 × 8.6 mm**, excluding screw heads and switch tab. Use six **2 × 6 mm rounded-head thread-forming screws for plastic**, measured under the head. The lid has 2.4 mm holes. The tray has 1.65 mm pilots 5 mm deep. Try the screws by hand with the case empty. Stop if a boss begins to split or a screw spins freely. Do not assume the original screws fit.
- **Dry-fit the switch first.** The optional 12 × 14 mm sample is an exact cut from the new tray. Print it open side up at 100% using the same settings as the tray. The H3C estimate is 0.65 g and 6 min 44 s. Drop the switch in from above with the actuator pointing through the outer lip. Lay a flat plastic card across the top to simulate the lid. The card should rest on the rim, and the switch should reach both stops without lifting the card or fouling the pins.
- The pocket measures **9 mm along the end × 4.2 mm inward × 4.2 mm high**. The front opening is 6 mm wide through a 1 mm lip. The rear shoulders leave 6.8 mm for the pins. These openings are estimates. Check again with insulated solder joints and the actual lid. Use a thin insulating shim against the fixed body if needed. Do not force the switch or bend its pins against the wall.
- Use thin, smooth, solderable metal strip about **3 mm wide and 0.1–0.2 mm thick**, two pieces about 17 mm long and one about 29 mm long. Round and deburr their ends. Use thin insulating tape, four small pieces of soft nonconductive foam and fine insulated wires that fit together through a 3.5 × 2.2 mm exit. Avoid conductive antistatic foam.
- The reference slice used the Bambu Lab H3C 0.4 mm nozzle, PETG Basic, textured PEI, 0.20 mm layers, four walls, 15% grid, no supports or brim. Bambu Studio estimated 14.10 g and 31 min 48 s. The four rings each have three layers. Check the first layer and let the plate cool before lifting them.

## Build and test

1. **With the batteries out**, identify the switch terminals that connect only in the ON position. Solder on the bench away from the print. Run one short strip to the negative output lead. Run the other through the switch to the positive output lead. Insulate every joint and unused pin. Leave the output disconnected from the sweater.
2. Set the tray with the switch on the right and the wire exit at the top. Lay the negative strip in the left groove and the switched positive strip in the right. The solder joints belong in the upper trough, outside the wells. Secure the flat tails. Tie the insulated lead pair to the round post with thread for strain relief. Keep the leads below the lid and check they cannot pull on the contacts.
3. Center the long strip in the lid groove. Secure only the middle so the ends can flex. This strip joins the two upper faces. No wires cross the lid seam.
4. Place a roughly 3 × 3 mm soft foam pad **between the plastic and the metal** at each of the four contact centers. Shape the tips into gentle bumps. The tips must reach through the rings while the rest of each strip lies flat in its groove. For a 3.2 mm cell, start with each metal face about **1.2–1.3 mm above the groove floor** before compression. This is a trial dimension. The 0.4 mm recess, 0.6 mm ring and half the 0.2 mm free space use 1.1 mm per side. Thin insulating tape over the flat strip sections adds protection at the rims. Keep the center pads bare and do not let tape lift the rings.
5. With no cells installed, check continuity from each strip to its intended lead, both switch positions and the end-to-end lid bridge. The tray strips must be isolated from one another. Check that closing the empty case creates no short. Use continuity mode only without cells.
6. Switch off. Place **one ring, one cell and one more ring** in each well. With the switch on the right, the left cell shows **+** and the right shows **−**. The marks in the tray indicate the face pointing up. Check that no exposed metal can reach a cell rim. Flip the lid top to bottom, align the six holes and tighten gently by hand in alternating order. If the lid bows, the cells rattle or a ring moves out of place, remove the cells and correct the fit.
7. Check the disconnected output in DC volts. ON should give approximately the sum of the two cell voltages with the same polarity as the original. OFF should disconnect power. If the reading is unstable, reversed or unexpected, remove the cells and inspect the contacts. Remove cells again before connecting or soldering the sweater. Verify the lights and switch on the bench before wearing. Stop using it if it warms, flickers, cracks or comes loose.

## Limits and safety

This is a dry-use prototype. Only the switch fit has a recorded physical test result. The screws are not captive. **Keep this prototype and loose cells away from children. For a child's sweater, use a commercially tested holder with a secure battery door.** Remove the complete pack before washing. Do not solder to a cell, recharge it or mix old and new cells. If a cell may have been swallowed, seek emergency care immediately.

See [CPSC button battery guidance](https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Button-Cell-Coin-Battery-Information-Center), the [Energizer CR2032 drawing](https://energizer.com/wp-content/uploads/2025/01/cr2032.pdf) and [Panasonic primary cell precautions](https://static6.arrow.com/aropdfconversion/190b6b202b0fbadcd75dede862543c79686347f6/cr-2032lbd.pdf#page=11).

## Rebuild from source

From the repository root, use the Python 3.14 development environment.

```sh
.venv/bin/python sweater-battery/build_holder.py
.venv/bin/python sweater-battery/draw_guide.py
.venv/bin/python sweater-battery/pack.py
.venv/bin/python -m unittest discover -s tests -p test_sweater_holder.py -v
```

The tests exercise stack clearance, ring coverage, contact channels, screw engagement space, switch travel envelope, wire outlet and exported meshes. Each saved slice applies only to the recorded model XML hash. Repeat the slice, revisit the drawing and update the pack when the model changes.
