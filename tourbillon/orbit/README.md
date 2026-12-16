# Orbit · Revision 5

**Printable prototype · Orbit v5 · H3C** · [Start with the PETG fit and gear plate](petg/README.md) before printing the full mechanism. Physical validation is pending.

A horizontal, spring-powered tourbillon demonstrator. The entire escapement and balance travel with the cage. The gold tab points toward the escape wheel. Underneath, a 16-tooth planet drives that wheel as it rolls around the fixed 104-tooth sun. A printed PETG mainspring drives the cage through two gear pairs. A smaller printed spiral returns the balance. The manual clutch allows winding with the motor attached.

![Assembled mechanism running under simulated power](preview.png)

## Does it run for an hour?

The runtime study below uses the original `orbit-v5-printable` mass estimates. The H3C update verifies slicing on the same geometry. It does not measure physical running time.

**Yes in the nominal model, with 38 min 30 s to spare.** At exactly one hour the cage had made 31.72 turns, the pallets had caught 6,187 pins, and 148.3° of wind remained. The last catch came at 5,909.896 s with 41.4° still wound. The replay includes five more seconds to confirm the stall. The cage averages about 115 seconds per revolution. Its speed varies with torque. This is a motion demonstrator without hands or a calibrated time display.

| Simulated trial | Wind | Last catch | Catches |
|---|---:|---:|---:|
| Nominal | 320° | 1 h 38 m 30 s | 10,037 |
| Half integration step | 320° | 1 h 38 m 50 s | 10,100 |
| Compliant gears, 0.38 mm backlash | 320° | 1 h 38 m 36 s | 10,094 |
| Higher bearing drag | 320° | 1 h 31 m 53 s | 8,947 |
| Reduced power and 55% efficiency | 320° | 1 h 32 m 54 s | 9,354 |
| Combined adverse trial | 320° | 1 h 15 m 16 s | 7,119 |
| Combined adverse trial | 300° | 1 h 09 m 21 s | 6,489 |
| Combined adverse trial | 280° | 1 h 02 m 08 s | 5,769 |
| Combined with compliant gears | 320° | 1 h 20 m 04 s | 7,666 |
| Combined with compliant gears | 280° | 1 h 05 m 43 s | 6,196 |
| Disconnected | 320° | No advance | 0 |

The 3 × 36 mm, four-turn drive ribbon has about 1.15 m of flexible length. At 320° the bending model estimates 2.00 J and 714 mN·m. It assumes a 1.8 GPa bending modulus. The timing spring is 1.60 × 3 mm. The drive increases speed by (168/16) × (152/24) = 66.5 at the cage, then another 6.5 relative to the cage. Each cage turn gives 195 catches. Use the v5 parts together.

Nominal efficiency is 70%. Combined trials use 85% of modeled torque, 60% efficiency, twice the escapement bearing loss, 0.40 mN·m cage loss, contact friction 0.19 and one pattern of pin errors within ±0.08 mm per coordinate. The 280–320° trials cover the final clutch interval. These are selected scenarios. **Physical runtime is unknown.** Breakaway drag, off-axis loads, print errors, spring creep, local stress at the roots, buckling and wear could shorten the run substantially or prevent startup.

## Inspect it first

Open Orbit-v5.FCStd in FreeCAD to inspect the stack. The pose properties move groups independently and the CAD springs stay relaxed. In the offline Orbit.html replay, choose **Cage** and 12× to follow the tab. **Sun** cuts away the upper mechanism. **Pallets** reveals the alternating contacts. Select **1 hour** for real-time playback there or **Final 15 s** for the stall. Drag to orbit and scroll to zoom. The first six seconds illustrate manual winding. The run uses the recorded nominal simulation.

## Print in stages

Use one model-only 3MF or STL per plate, as oriented, 100% in mm. The reference Bambu Studio slices used the H3C, 0.4 mm standard-flow nozzle, PETG Basic, textured PEI, 0.20 Standard, four Classic wall loops, 50 mm/s outer walls, no supports or brim, 95% Grid infill except 15% for both decks. All 24 plates sliced without a plate warning. Including coupons the estimate is **1,092 g and 32 h 02 min**. MotorDeck needs 234 × 237.3 mm. No machine instructions are included.

1. **Coupon and DriveCoupon first.** For Coupon use the included bench/fit-guide.svg. For DriveCoupon hold the notch left and the largest holes up. From left to right the 608 bores measure 22.02, 22.12 and 22.22. The 625 bores beneath them measure 16.02, 16.12 and 16.22. Each bottom group tests the 8 mm shaft (8.00/8.10/8.20), 5 mm shaft (5.00/5.10/5.20) and 4 mm sliding pin (4.30/4.40/4.55). Check the actual bearings, pins and shafts. Correct bore fits locally. Avoid scaling the gears.
2. **Test the drivetrain unloaded.** Print HeadDeck, MotorDeck, Splice0, Splice1, CageInput, Sun, Carrier, Planet, Boss, EscapeWheel, Transfer, TransferPinion and DriveGear. Check flatness, tooth edges and bore alignment. A bearing should turn as freely installed as loose. Deburr the first layer. Reject tilted axles or gear binding.
3. **Test the oscillator.** Print PalletFork, Balance, Spring and Crown. Verify free motion and alternating catches under gentle forward pressure before adding the motor spring.
4. **Test the motor.** Print WindingHub, LiftRing, Winder, Bank and Mainspring. The mainspring is about 214 g and 6 h 08 min. Cool fully, lift evenly and inspect every turn for gaps, fused strands, buckling or cracks. Check both roots before each wind.

## Hardware

Dimensions in mm. Sleeves contact bearing inner races only. Use square, deburred ends, low-drag bearings, straight ground shafts and a compatible retaining adhesive for fixed joints. Keep adhesive away from bearing seals and sliding surfaces. Have M3 and M4 taps, a straight mandrel, calipers and a square available.

| Count | Item |
|---:|---|
| 2 | 608 bearings, 8 × 22 × 7, deck and sun |
| 4 | 625 bearings, 5 × 16 × 5, two each for DriveGear and WindingHub |
| 8 | 623 bearings, 3 × 10 × 4, two each for transfer, planet, fork and balance |
| 6 | Shafts Ø8 × 48, Ø5 × 60 and Ø3 × 30, 47, 48 and 60 |
| 1 | Smooth steel clutch pin Ø4 × 75 under head, head Ø7 × 6 |
| 18 | Fifteen Ø4 × 12 escape pins, three Ø4 × 16 pallet and impulse pins |
| 3 | Cage sleeves 8.1 ID × 11.4 OD, lengths 2, 5 and 7 |
| 2 | Motor sleeves 5.1 ID × 7 OD, lengths 13 and 1 |
| 5 | Sleeves 3.1 ID × 4.4 OD, lengths 3, 6.6, 2, 10 and 20 |
| 4 | Flexible shaft keepers for Ø3 in widths 0.6, 1.6 and 1.6, plus Ø5 width 3.6 |
| 11 | M4 pan heads up to Ø7.2 × 3, eight × 12 for straps and three × 16 for sun |
| 10 | M3 pan heads up to Ø5.6 × 2.4, four × 8 for timing spring, two × 12 for crown, two × 50 for hub, two × 55 for outer clamp |

## Fit the train and cage

![Height chart for all four axes](stack.svg)

Motor toward you, tall motor post at right, deck tops at Z0. The decks meet 64 mm toward you from the cage center. Dry-fit every stack before fixing parts. Tap the 3.4 mm pilots M4 and 2.7 mm pilots M3. Clean away chips before seating bearings.

1. Join the decks flat using both straps over the seam and eight M4 × 12 screws. Check centers along the midline from the cage toward you, first 105.75 to the transfer, then 110.55 to the motor. Aim within 0.15 mm for each spacing.
2. Install a 608 in HeadDeck at Z−6 to 1. The **rotating** Ø8 shaft runs from −7 to 41. Fit the 2 mm sleeve, fix the 24-tooth CageInput to the shaft at Z3–10, then fit the 5 mm sleeve. Install the second 608 flush in Sun. Slide Sun over the shaft, secure it to all three deck studs with M4 × 16, then add the 7 mm sleeve. Verify the shaft turns without bearing preload. Adjust spacer lengths to allow a small amount of axial play.
3. Seat 623s flush at both faces of Carrier at the planet bore, 72 mm from center. Fix Planet flush to the bottom of the Ø3 × 47 shaft. Install the 6.6 sleeve and insert from below, then add the 2 mm sleeve above. The planet must turn freely. Fit the carrier to the central shaft at Z29–41 with Planet meshing with Sun at Z15–22. Fix Carrier to the **central shaft**. Check free movement through a full orbit.
4. Fit the 15 short pins flush underneath EscapeWheel, with 6 mm showing above. Fit Boss at Z43–56 and the wheel at Z56–62. Fix both to the rotating planet shaft, leaving about 0.4 mm below the lower sleeve. For initial phasing point the planet toward you and set one pin 42° counterclockwise from right. Check the planet and wheel move as one. Viewed from the moving cage, the wheel should make 6½ forward turns per cage turn.
5. Bond TransferPinion to the raised hub of Transfer on a mandrel. Fit a 623 flush at each end. Set the fixed Ø3 × 30 shaft flush underneath MotorDeck. Add the 3 mm sleeve, transfer group with pinion up, then the narrow keeper with 0.4 mm end play. The 152-tooth wheel meshes with CageInput. The 16-tooth pinion above meshes with DriveGear. The 16-tooth Planet has a different profile.
6. Fix the Ø5 × 60 motor shaft flush underneath. Fit 625s flush at both ends of DriveGear and both ends of WindingHub. Slide on the 13 mm sleeve, DriveGear with boss up, 1 mm shim, hub with tapped holes up and 3.6 mm keeper. Leave about 0.4 mm end play. Turn the train slowly by hand through a complete drive turn before installing the fork. Both hub and drive must turn independently. With the unpowered hub and drive installed, test the sliding pin in all nine sockets before adding the fork.
7. Fit the Ø3 × 48 fork and Ø3 × 60 balance shafts in Carrier, with bottoms at Z33, 4 mm recessed above the carrier underside. Their tops reach 81 and 93. Use 10 and 20 mm sleeves on the raised seats. Follow the bearing, pin and spring details of steps 3 and 5–7 in the included bench/README.md, using **Carrier top as the local zero** and Planet toward you. Skip the gravity drive. Verify the lever slot faces the balance and the impulse pin moves freely. Attach Crown with the two M3 × 12 screws, tab over Planet. Check for rubbing as the cage turns.
8. Place relaxed Mainspring over the hub and post at Z48. Fit LiftRing and Winder above it. Align their offset pin holes at twelve o’clock. The arm points 10° below horizontal right. Clamp the hub with two M3 × 50 screws. Fit Bank over the outer tab and secure with M3 × 55. Avoid distorting the strip. Check the pin seats fully in the gear with 8 mm engagement. Raising it 14 mm leaves 6 mm clearance.

## First wind and validation

Use a flat, secured base and a clear protective shield. Keep clear of the rotating arm, exposed teeth and loaded spring. The pin carries an estimated 45 N at full wind. Never release a wound hub with the pin out. There is no automatic ratchet or overload clutch.

- With the drive unloaded, hold the central grip, lift the pin and turn **clockwise from above**. Start with 40°, then 80°, guiding it back to neutral by hand each time. Increase only after checking spring return, clamps, pin and gear train. Stop for whitening, root cracks, permanent set, buckling, rubbing or a sticking pin.
- **320° from relaxed is the design limit**. The arm then points 30° above horizontal right. Mark this position. Do not force the arm against the stop. Ease back to the first aligned socket, seat the pin until its head lies flat and transfer the load gradually. Nine sockets give 40° intervals. The model starts with about 10.7° counterclockwise balance displacement. A gentle starting impulse may be needed.
- Before rewinding, take the remaining torque on the grip and relieve pin load. Wind only to the original mark. To store, hold the grip securely, withdraw the pin and guide it back to neutral.
- Record the actual starting angle, time to first and last alternate catch, cage turns at 10 and 60 minutes, and residual angle. Check for drift after several cycles. A repeated stall at one position suggests gear runout or interference. Check the unloaded cage and each bearing pair before changing the spring.

The FreeCAD study checked 96 solids at 51 sampled poses. Separate checks cover gear profiles, winding clearances and clutch travel. The beam model predicts under 0.92% nominal bending strain across the numerical sweep. Neither the strain estimate nor slicer success establishes a safe fatigue life. No physical print, endurance or timing test has been performed.
