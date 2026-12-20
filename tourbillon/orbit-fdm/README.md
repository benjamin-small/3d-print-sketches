# Orbit F1 · printed tourbillon experiment

F1 is a horizontal, gravity-seated mechanism with **18 printed parts and no purchased hardware**. Its two springs, sliding clutch and rotating cage are all printed. This is an experiment in replacing the metal hardware. Start with the pivot trials. The assembled mechanism has no physical test results. Keep the power spring relaxed.

![MuJoCo replay of F1](preview.png)

## First prints on the H3C

[First-test.3mf](First-test.3mf) contains all 16 test pieces. The H3C estimate is 62.57 g and 2 h 25 min. To run just one experiment use the appropriate subset below. Each file contains the original bed orientation at 100% scale in millimeters. Keep the relative positions within a file. The colors in the diagrams identify the pieces. The files contain geometry only.

Use PETG Basic on a 0.4 mm standard flow nozzle with 0.20 mm Standard, textured PEI, Classic walls, four wall loops, 50 mm/s outer walls, 95% Grid, no supports or brim. Use 15% Grid for Deck only. Check the first layer and the preview for each print. Use the same spool on mating surfaces for the first trial. For color, try a contrasting pointer and clips, and separate colors for the complete wheels, frame and springs.

![Test plate and stand](first-test.png)

1. **[Gear pins](Gear-pins.3mf) · 1.25 g · 13 min.** Use the long four-hole bar from v5. Insert a matching pair of printed pins from underneath. The 1, 2 and 3 notches in their heads mean 2.8, 2.9 and 3.0 mm. Choose the largest freely turning size. Use the isolated hole for the toothed arm. The matching small gears go in the nearest, middle and farthest hole for one, two and three dots respectively. Roll gently near the middle of each arc. These pins allow a quick check while the steel shafts are in transit. F1 retains the one-dot sun pair. Its other two gear pairs have different tooth counts.
2. **[Pivot stand](Pivot-stand.3mf) · 29 g · 1 h 09 min.** Turn the bridge feet down. Lift the gear up through it from below until the narrow groove sits just above the bridge. Slide a red-coded C clip sideways into that groove and lower the shaft onto it. Save the spare clip. Slide the round collar over the shaft, then fit the pointer to the hex. Turn slowly both ways and lift slightly to check the clip stays seated. Report sticking, scraping, tilt, cracking or whitening. This tests the actual axle, collar and retainer in the carrier's 12 mm bearing length. It carries less weight than the assembled escape wheel.
3. **[Clearance bars](Clearances.3mf) · 32.4 g · 1 h 15 min.** Lower each loose bar over the 4, 6, 8 and 10 mm posts. The one-, two- and three-notch bars add 0.20, 0.30 and 0.40 mm to each diameter. Start loose. Try one hole on an end post separately if the whole bar binds. Record the smallest clearance that slides freely, and any first-layer lip. The model uses 0.30 mm. A snug stationary key and a free-running pivot serve different functions.

The entire mechanism alone is about **780 g and 25 h 06 min** summed across separate slices. The trials are extra. Reuse the stand's Planet, Retainer and Collar if undamaged. The v5 timing spiral is also interchangeable. Skip the duplicate prints. The reported times are slicer estimates and exclude manual changes and retries.

## Dry assembly

Lay Deck flat with the tall, offset motor post at the right near you. All joints rely on their shape and vertical seating. Keep the assembly horizontal and lift it by the base. Avoid glue on moving surfaces. Check movement at every step.

1. Put CageInput on the far 8 mm post, teeth down. Put Transfer on the middle 8 mm post, smaller gear up. Mesh the two, then lower Sun over the central tube onto its three pegs. Fit Drive to the 10 mm post with the raised hub up. Turn the wheels by hand and check for even backlash through full turns.
2. Assemble Planet, Retainer and Collar on Carrier as on the stand. Fit Escape to the hex above the collar, pins up. With the planet toward you, set a pin about 42° counterclockwise from the right. Lower Carrier onto the CageInput hex while meshing Planet with Sun. Adjust the drive by hand to line up the key. Check that the collar carries the wheel and the clip stays seated through a full orbit.
3. Lower Lever onto the shorter pivot, pins down and slot toward the taller pivot. Fit Balance with its off-center hole toward that slot. Drop Impulse into the hole from above. The head sits in the shallow recess. Verify it enters the slot. Move the balance gently to check alternating catches without forcing either pallet.
4. Seat TimingSpring on the two hub pegs and the two outer post pegs. Add Crown to the tall pillars with the tab above Planet. Check return, loose pegs, rubbing and tooth engagement. A gentle push on Drive should advance the cage and alternate catches.
5. For an **unloaded fit check only**, place Sleeve on the center boss of Drive, then the relaxed PowerSpring over the motor pivot with its outer foot on the two fixed pegs. Align Drive to the spring, drop Clutch through both holes and check that lifting it 14 mm disengages both pins. The 12 sockets index every 30°. There is no ratchet, winding stop or positive hold-down. The long clutch prongs, thin hub walls and gravity-seated fasteners need retention and load testing before powered operation. Do not apply the v5 winding procedure or the simulated wind to this prototype.

## What the calculations show

F1 replaces the bearing stacks with printed journals and small thrust shoulders. The compound gear, wheel pins, pallet pins and pivot posts are integral. The frame fits one bed. The planets and cage transmit torque through hex keys. The 3 mm thick mainspring uses the v5 spiral path with height reduced from 36 to 16 mm. The first two stages change from 66.5 to (152/32) × (136/40) = **16.15 cage turns per drive turn**. This increases available torque at the cage for a given motor torque. The fixed 104-tooth sun and 16-tooth planet retain 6.5 escape turns relative to the cage per orbit.

[Simulation data](simulation.json) use sliced mass estimates, CAD-derived inertias, the printed ribbon model at 1.8 GPa, 60% assumed drive efficiency and a rigid ratio constraint. Separate sliding-friction torques use assumed coefficient × weight × effective thrust radius. Coefficients are scenarios, with no measurements yet. The lever and balance start displaced. Winding in the viewer is illustrative.

| Virtual wind | Thrust coefficient | Step | Ordered catches | Last catch |
|---|---|---|---|---|
| 180° | 0.08 | 0.4 ms | 739 | 13 min 36 s |
| 180° | 0.16 | 0.4 ms | 3 | 5 s |
| 180° | 0.16 | 0.2 ms | 119 | 7 min 48 s |
| 270° | 0.16 | 0.4 ms | 719 | 19 min 30 s |
| 270° | 0.16 | 0.2 ms | 907 | 26 min 17 s |
| 270° | 0.24 | 0.4 ms | 1 | 0.06 s |

The replay shows the 719-catch scenario. The solver waits five more seconds to identify a stall. The step sensitivity rules out a reliable runtime forecast. Radial loads, stiction, wear, peg movement, torsional backlash, clutch bending, PETG creep and misalignment could prevent even the first cycle. The goal for this revision is repeatable, low-friction motion by hand.

[Geometry checks](fit.json) cover all 153 pairs at rest, selected rigid motion, clutch insertion at all 12 indices and gear spacing within ±0.15 mm. They omit flexing during assembly and do not cover the worst possible combination of pivot play and frame distortion. [Slice checks](verification.json) cover each model and trial plate. The model-only files contain no G-code.
