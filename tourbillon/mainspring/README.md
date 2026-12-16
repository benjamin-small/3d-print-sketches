# Windup · Revision 3

The **Mainspring** stores energy in a printed PETG spiral. As its inner hub turns, the large **Reel** pulls a cord attached to the escape wheel's smaller **Barrel**. **Spring** is the separate, smaller balance spring that regulates the beat. This tabletop prototype has a stationary escapement. A rotating tourbillon cage and clock hands are future work.

![Windup replay at release](preview.png)

## Start small

Print **Coupon** first. Follow the fit guide and coupon checks in the Gravity manual. Both files are in the print pack’s bench folder and the repository’s tourbillon/bench folder. Use the instructions below for the drive. If you have built Gravity already, keep its escapement and remove the sheave, cross shaft and two end shims. Reuse the pulley bearings if they turn freely. The only new prints are **Stand**, **Reel** and **Mainspring**.

Use the STL or model-only 3MF for each part at 100% in mm, flat face on the bed as supplied. Slice each separately. The reference process was Bambu Lab X1 Carbon, 0.4 mm nozzle, PETG Basic, textured PEI, 0.20 Standard, four walls, 50 mm/s outer wall, no supports or brim, cubic infill at 95% except Bed and Stand at 15%. All ten plates including Coupon total about 366 g and 13 h 15 min. The three new plates account for 126 g and 5 h 8 min. The mainspring alone uses about 21.5 g and 54 min.

Use one dry roll for both springs. Cool the plate before lifting them. Reject separated layers, welded turns, missing walls, a kink at either end or a spiral that will not lie flat. Check the large ribbon at several points against its 1.80 mm width and 7.2 mm height. Bending stiffness varies roughly with the cube of width. A 0.1 mm change can shift the torque by about 17%.

## Hardware and shared escapement

Follow the Gravity manual through **assembly steps 1–7 only**. Use a fresh 0.30 mm low-stretch cord about 0.6 m long. Align the pair of barrel holes opposite wheel pin zero along the negative X axis of the unrotated parts if matching the replay. Pin zero in the model points right before the wheel rotates. Leave the cord free at its other end.

For a complete build, use the Gravity hardware list with these changes.

- Omit the weight, 24 mm cross shaft and two 1 mm pulley shims. Use eight low-drag 623 bearings in total.
- For the motor add one 3 × 50 mm smooth steel shaft, a 6 mm thrust tube (3.1 ID × 4.4 OD), a snug 1.6 mm keeper ring, and four M3 × 12 small pan-head screws. The original four M3 × 8 screws stay on the balance.
- Have a separate removable 3 × 60 mm smooth pin to lock the reel during winding. Use a second clamp or fasten the stand on a flat board. No table overhang is needed.

## Motor assembly

![Top view and winding index](layout.svg)

Directions are viewed from above. Z heights are measured from the **top** of the 8 mm thick Stand. Put the tall outer post on the right.

1. Test-fit the bearings and shaft. Tap both pairs of 2.70 mm pilot holes in the post and reel hub for M3, to at least 6 mm usable depth. Clean out chips. Set the shaft square with its lower end flush under the stand. Its top should reach Z = 42 mm.
2. Seat the reel bearings flush in opposite ends of its central bore. They occupy Z = 6–10 and 36–40 mm after assembly. Use a straight mandrel to keep them aligned. Fit the 6 mm tube on the shaft, lower the reel with its high boss up, and add the keeper with about 0.4 mm axial play. The reel must sweep freely between the two spoke limits. Check without the spring first.
3. Set the reel as shown on the right of the diagram. The drilled spoke points upper left. The plain right spoke sits just clockwise of the fixed stop. The holes on top of the boss run left to right. Lay the relaxed Mainspring over the boss and post. The spiral runs counterclockwise from the hub outward. Both seats should be level at Z = 40 mm. Install the four M3 × 12 screws through the spring, tightening evenly until just seated. Keep the turns free.
4. **Test the motor alone.** Hold the rim and turn clockwise in small steps. Guide it back by hand. Verify clearance below the full ribbon and check for rubbing, permanent set, or white marks at the roots. A spring scale pulling tangentially at the groove should read roughly 0.077 N at 50° and 0.155 N at 100° (about 8 and 16 gram-force). These are targets from the model. Big deviations warrant checking ribbon thickness, bearing drag and clamp alignment before printing the rest. Keep the spring relaxed between trials.
5. **Set the wind.** Turn the rim clockwise to **100°** until the spoke hole aligns with the small hole in the angled stand arm, 68 mm from the axis. Slip the loose 3 mm pin through both holes from above, clear of the ribbon. The integral stop limits travel near 109°. Do not force the rim against it. Keep a hand on the rim while inserting or removing the pin. Never let the disconnected reel snap back.

## Cord and first run

1. Place the two bases on the same flat surface. The motor shaft is nominally **68 mm right and 185 mm toward you** from the escape shaft. The cord passes through the empty guide opening and touches the left side of both drums. Keep the taut run about 9.5 mm above both base tops.
2. With the motor locked, wrap the free cord counterclockwise around the small barrel by hand, just under two side-by-side turns from its attachment to the left tangent. Aim for about 144 mm on the barrel and at least 140 mm of usable payout. Avoid crossing the turns. Never rotate the wheel backwards through a locked pallet.
3. Run the cord toward you. Follow the large reel groove counterclockwise for about 20° to the small hole in its lower lip. Thread the cord down through the hole and secure it with a removable stopper knot larger than 1.7 mm underneath. Keep the knot below 4 mm high and tidy the tail. Slide the motor along the cord direction until slack just disappears, then clamp both bases. Check the cord clears both flanges, the bench slot and the stand.
4. Hold the rim, lift the locking pin out, then gently take up tension. Start with the balance about 10° counterclockwise from neutral. Release the rim and balance together. Check that the escape wheel advances counterclockwise one catch at a time. If a pin skips, a coil rubs or the line leaves the groove, restrain the rim and unload before adjusting.
5. **Reset manually.** Hold the rim, slacken the line by moving the motor closer, undo the reel knot and disconnect the cord. Guide the reel to rest. Rewrap the free end around the stationary barrel, then wind, pin and reconnect the reel. Adjust the free line length for the wheel's new starting phase. This prototype has no winding clutch.

## Evidence and limits

The 32-second replay follows the spring down to a stall. At the assumed 1.8 GPa bending modulus, the 100° wind holds **10.79 mJ** and supplies **12.41 mN·m** at the reel. The nominal run records 53 ordered catches, the last at 25.96 seconds with roughly 5° of wind remaining at the end. Disabling the drive gives zero catches from the same starting pose. Fourteen 16-second trials passed the motion checks, including changes to time step, friction, stiffness, cord compliance and fit.

FreeCAD reopened 55 solids and checked 84 poses with no unexpected solid overlap. This checks rigid parts and relaxed clamps. Separate beam calculations sampled the ribbon to 110°, estimating at least 6.05 mm between turns and up to 8.8 mm of sag at 80% modulus, against 23 mm or more above the stop and reel away from the hub. Estimated peak ribbon strain was 0.24% over that sweep, excluding local stress concentration. Bambu Studio sliced ten individual plates without warnings, including continuous outer paths on all 36 mainspring layers.

These are digital results. No physical assembly or life test has been performed. PETG creep, fatigue, layer adhesion, actual stiffness, out-of-plane instability, cord tracking, breakaway friction and the printed fits remain unverified. Treat the predicted run time as a bench target. The two springs are replaceable.
