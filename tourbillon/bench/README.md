# Gravity bench · Revision 2

A horizontal, weight-driven, stationary escapement for the tabletop tourbillon project. The 120 mm balance carries a replaceable three-turn PETG spring. A hanging mass turns a 24 mm drum. Fifteen steel pins on the escape wheel alternately catch two pins on the pallet lever.

![Bench 02 simulation](preview.png)

This is the first printable bench prototype. Revision 1 was a smaller motion study. No parts interchange. There is no rotating cage or clock display yet. The results below establish digital fit, slicing and simulated motion. Physical assembly, spring life and running time remain unverified.

## Print the coupon first

Use either the model-only 3MFs or the STLs at 100% in mm, one file per plate. All parts are already oriented with a flat face down. Use the same roll and process for the coupon and moving parts.

| Setting | Sliced here |
|---|---|
| Machine and material | Bambu Lab X1 Carbon, 0.4 mm nozzle, PETG Basic, textured PEI |
| Process | 0.20 mm Standard, 4 walls, 50 mm/s outer wall |
| Sparse infill | Cubic, 95% except **Bed** at 15% |
| Brim and support | Off |
| Estimated total including coupon | 242 g and 8 h 15 min across eight individual plates |

The files contain geometry only. Select these settings in your own project. Keep the first layer flat and the steel contact surfaces free of plastic burrs. Let the plate cool fully before lifting the spring. Keep the spring flat while removing it, and clear any strings between turns.

![Fit coupon and bearing positions](fit-guide.svg)

1. Print **Coupon** first, about 16 g and 37 minutes. Orient the notch left and the open slot down. Test the center sizes with your actual hardware before committing to the full plate.
2. The bearing outer ring should enter the 10.12 mm pocket squarely under finger pressure. A bearing should turn as freely installed as loose. The 4 mm pins and 3 mm shafts should slide into their matching holes without tipping appreciably. Dry-fit the 4 mm pin in the fork slot. It should slide freely with about 0.44 mm total side play.
3. If snug, remove the first-layer lip and finish holes squarely by hand using the coupon to establish the tool size. If only a different column works, change BEARING, DOWEL or AXLE in fit.py and regenerate before printing. Do not scale the entire part. Reject loose bores that let the axis wander. Test an M3 tap on the small 2.70 mm pilot.
4. Next print **Barrel**, **EscapeWheel**, **PalletFork**, **Balance**, **Sheave** and **Spring**. Print **Bed** last. Reject a warped bed, a split spring root or a visibly tilted pin. Verify the free spring lies flat and has continuous, separate turns.

## Nonprinted parts

All lengths are mm. Cut tube ends square and deburr them. Select a sliding fit between each ground shaft and its bearing inner rings before bonding anything.

| Qty | Item |
|---:|---|
| 8 | Low-drag 623 bearings, 3 bore × 10 OD × 4 wide. Two per moving axis including the cable pulley. Prefer open or metal-shielded bearings that turn freely. |
| 4 | Smooth 3 mm shafts, lengths 30, 48, 60 and 24. The 24 is the horizontal pulley axle. |
| 15 | Smooth 4 × 12 steel dowels for the wheel. |
| 3 | Smooth 4 × 16 steel dowels for the two pallets and impulse pin. |
| 5 | Thrust spacers, 3.1 ID and 4.4 OD or equivalent touching only the inner race. Lengths 3, 10, 20 plus two 1 mm pulley shims. |
| 3 | Snug elastic keeper rings cut from tubing to grip the 3 mm shafts. About 5 OD, widths 0.6, 1.6 and 1.6. |
| 4 | M3 × 8 small pan-head screws for the hub and anchor. |
| 1 | Approximately 1 m of 0.3 mm low-stretch cord and a 12 g hanging load including its attachment. A tied stack of washers works. |
| — | Calipers, square, M3 tap, hand reamers as needed, small clamps and a slow-setting adhesive compatible with PETG and steel. |

## Assembly

Keep the plate horizontal, with the pulley notch toward you. Left and right refer to this view. All quoted heights are from the **top** of the flat plate. Use the height table in fit-guide.svg.

1. **Plate and axles.** Test the three vertical shafts in the plate. From the pulley end, use 30, 48 and 60. Their bottoms sit flush with the underside, giving tops at 22, 40 and 52. The centers are 60 then 30 apart. Hold them perpendicular in both directions while fixing them. A 0.15 mm offset at the working height is already significant. Tap the two holes in the tall spring post and the two lateral holes on the balance boss for M3. Keep chips out of the bearings.
2. **Drum and wheel.** Attach the cord through the pair of small flange holes. Keep the knot flat beneath the flange, clear of the plate. Bond the narrow end of the drum to the underside of the wheel hub with the flange facing down. Use a straight alignment mandrel through the two bores and remove it before the adhesive sets. Keep both bores clean. Mount the fifteen 12 mm pins from the wheel face, flush with the underside, leaving 6 mm standing up. Check a common tip height around the circle.
3. **Bearing pairs.** Seat the wheel bearings flush with the bottom of the drum and top of the wheel. Seat the lever pair flush with both faces. Insert the balance pair from the underside, the lower one flush with that face. The upper one ends **7 mm below** the raised boss top. At each axis align both bearings on a straight shaft without squeezing their inner rings. If needed, use tiny dabs of adhesive on the outer race only. Keep adhesive out of shields and races. Confirm easy rotation before proceeding.
4. **Wheel.** Slide the 3 mm long thrust tube over the short shaft, then the drum and wheel. Fit the narrow keeper above the upper inner race, leaving about 0.4 mm free play. Check the wheel coasts freely and the drum clears the plate. Fit the other two axes with the same free play. Keepers guard against lift, they should never press on the rotating races.
5. **Lever.** Fit two 16 mm pins flush with its upper face so 8 mm project down. Place the 10 mm tube on the middle post and lower the lever with its slot toward the balance. Turn the wheel slightly to clear both pallets. Fit the second keeper. With the lever centered a wheel pin at about 42° counterclockwise from right is a useful starting position. Gently rock the lever to check that catches alternate without either pin dragging on the wheel face.
6. **Balance.** The 16 mm impulse pin goes in the radial hole 9 mm from center. Leave **8 mm below** the flat underside. Its upper end is recessed inside the boss. Put the 20 mm tube on the tall central post. Drop the pin into the fork slot as you lower the balance, then install the final keeper in the recess. The rim notch faces away from the pulley when centered. Check a smooth swing with no rubbing or bearing preload.
7. **Spring.** Center the lever and balance. Locate the relaxed spring with its tab pointing right. Start two M3 screws through the hub into the balance, then two through the tab into the tall outer post. The spring should sit naturally on both seats. Tighten evenly just until secure. If the lever moves away from center, correct the alignment before winding. The level ribbon starts 7 mm above the moving rim. Check clearance through a complete swing.
8. **Pulley.** Seat two bearings flush in the sheave and pass the 24 mm cross shaft through them, with one 1 mm shim at each side. Drop the shaft into the open slots and center the pulley. Retain the shaft at its ends only. The pulley must turn freely. Clamp the plate flat at the table edge with the pulley end projecting about 25 mm past the edge. Check that the load and cord clear the table.
9. **Wind and release.** Wind about seven side-by-side turns on the drum. As seen from above, the line runs counterclockwise from its anchor to the free end. It leaves the left tangent toward you, goes over the pulley and hangs down. Pulling the free end should turn the wheel counterclockwise. Allow at least 450 mm of unobstructed travel with a soft catch below. Start at 12 g total. With the load supported, turn the balance about 10° counterclockwise from neutral, ease the cord taut and release. Recover the weight before rewinding. Lift the lever clear of the wheel pins before turning the drum backward. On this bench that requires removing the balance and lever. For repeated trials, slacken and wrap the free cord around the stationary drum by hand instead.

If the mechanism stalls, remove the load and check the three axes and pulley individually before changing the mass. A stall at the same pin suggests runout, pin height or a burr. Repeated stalls at the same side suggest spring bias or a tight fork. If it jumps pins, stop and check the wheel, pallet spacing and banking posts. The tested load range was 10–14 g. Avoid forcing the wheel through a locked pallet.

## Evidence and limits

Bambu Studio 02.09.02.62 sliced all eight 3MFs with no plate warnings. Each profile produced the expected layer count. The support-free meshes each have a single manifold body. FreeCAD 26.3 reopened 49 solids and checked 84 poses including travel extrema. The solid checks exclude intended moving contacts and use the neutral spring at the clamped interfaces. Separate tests check contact order, locking and clearances on the recorded motion.

MuJoCo ran 14 cases for 72 seconds each, varying step size, drag, friction, stiffness, load, slot width, axle spacing and individual pin positions. All passed the ordered-contact and swing checks. After six startup intervals, the 12 g case recorded 142 intervals averaging 0.4844 s with 377 mm of drop. A separate drive removal test reduced peak swing from about 9.2° to 0.02°. The mechanism is load-sensitive and has not been regulated as a clock.

The model uses a taut single-layer line, equivalent pulley inertia, fixed axes, estimated bearing drag and a curved-beam spring. At a trial bending modulus of 1.8 GPa the calculated spring rate is 4.47 mN·m/rad. At 80% of that modulus, calculated self-weight sag is about 2.1 mm. Neither value is a measured property of your print. Bearing alignment, breakaway drag, line tracking, PETG creep and fatigue still require bench testing. No physical print or live printer command was performed.
