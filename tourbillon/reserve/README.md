# Reserve · Revision 4

A single tabletop unit with a replaceable printed PETG mainspring, two stages of speed increase and a manual pin clutch. Two printed decks bolt together. The motor stays attached during winding. There is no cord, suspended mass or external power. The smaller balance spring regulates the escapement. This is still a stationary bench mechanism without hands or a rotating tourbillon cage.

![Integrated motor, gear train and balance](preview.png)

## What one wind delivers in simulation

A 320° wind stores an estimated 0.361 J. The spring starts at 129 mN·m, giving about 1.04 mN·m at the escape wheel after the assumed 80% train efficiency. The large spiral **opens** while winding clockwise. Its radii and handedness differ from Windup v3. Do not substitute that spring.

| Trial | Last catch | Catches |
|---|---:|---:|
| Nominal, 320° | 18 min 57 s | 2,312 |
| Compliant gears with 0.38 mm backlash | 18 min 54 s | 2,312 |
| Half time step | 18 min 54 s | 2,312 |
| 300° wind | 17 min 23 s | 2,126 |
| Three times bearing drag | 16 min 02 s | 1,830 |
| Combined adverse assumptions | 11 min 05 s | 1,258 |
| Drive disconnected | No advance | 0 |

The nominal beat becomes irregular at the end. The last isolated catch followed a 2.38 s gap. The model stalls with about 42° still wound. Results are simulations, not measured endurance or a guaranteed range. The 20 min 24 s soft-spring trial ran slower and delivered fewer catches than nominal. Dimensions, layer adhesion, root stress, out-of-plane stability, creep, friction and breakaway torque need physical testing. The nominal replay includes four seconds after the last catch.

## Print order

1. Start with **Coupon** and **DriveCoupon** using the same material and process as the finished parts. Use the original coupon as shown in the included bench/fit-guide.svg. For DriveCoupon put the notch left and large bores up. Left to right, the large bores measure 16.02, 16.12 and 16.22. The shaft bores below them measure 5.00, 5.10 and 5.20. The smaller holes beside those measure 3.30, 3.40 and 3.55. All dimensions here are mm. Test your bearings, shafts, the sliding pin and an M4 tap on the 3.40 pilot. Bearings must turn freely with no rocking. The clutch pin must slide without binding.
2. Print **WindingHub, LiftRing, Winder, Bank, DriveGear, MotorDeck and Mainspring**. Check the complete clutch stack before committing to the rest. The spring uses about 54 g and 1 h 53 min. Let it cool fully, then lift it evenly. Reject fused turns, white stress marks, gaps, curling, cracked roots or thin spots. The ribbon is 2.60 wide by 10 high. Its free length is about 1.15 m.
3. Print **Transfer, TransferPinion, EscapePinion, EscapeWheel, HeadDeck, Splice0 and Splice1**. Test the gears together before installing any pins or the balance. Finally print **PalletFork, Balance and Spring**. The escape wheel, fork, balance, small spring and original coupon are shared with v3. A barrel glued to the wheel would need to come off. Use a fresh wheel if removal would damage the hub.

Use one STL or model-only 3MF per plate, at 100% as supplied. Reference slicing used Bambu Lab X1 Carbon, 0.4 nozzle, PETG Basic, textured PEI, 0.20 Standard, four walls, outer wall 50 mm/s, no brim or support, 95% cubic infill except both decks at 15%. All 19 plates including coupons total about 666 g and 24 h. The largest part is 234 × 238.5. Check the actual printable area and the first layer of every gear. Remove any elephant foot before meshing. The files contain no machine instructions.

## Hardware

| Quantity | Part |
|---:|---|
| 8 | Low-drag 623 bearings, 3 × 10 × 4. Two each for escape, transfer, pallet and balance. |
| 4 | Low-drag 625 bearings, 5 × 16 × 5. Two each for DriveGear and WindingHub. |
| 4 | Ground 3 mm shafts, lengths 30 twice, 48 and 60. |
| 1 | Ground 5 × 60 motor shaft. |
| 1 | Smooth headed steel drive pin, 3 diameter × 50 under head. Head about 6 diameter × 5 high. A 55 mm smooth pin with a firmly bonded 5 mm long collar also works. |
| 15 + 3 | Smooth 4 × 12 wheel pins and 4 × 16 pallet and impulse pins. |
| 4 | Thrust sleeves on the 3 mm shafts, 3.1 ID × 4.4 OD, lengths 3 twice, 10 and 20. |
| 2 | Motor thrust sleeves, 5.1 ID × 7 OD, lengths 13 and 1. |
| 5 | Snug flexible keeper rings, widths 0.6 twice and 1.6 twice for the 3 mm shafts, 3.6 wide for the 5 mm shaft. |
| 8 | M4 × 12 pan-head splice screws, heads up to 7.2 diameter. |
| 8 | M3 pan-head screws, four × 8 for the balance, two × 25 for the winder and two × 30 for the outer clamp. Use heads up to 5.6 diameter. |

Also have a square, calipers, M3 and M4 taps, a straight alignment mandrel, hand finishing tools and a slow-setting adhesive compatible with your PETG and metal. Sleeves and retainers should contact the inner race only. Check each actual bearing shield for clearance.

## Build the drive

![Bearing stack and clutch positions](stack.svg)

Orient the long assembly with the motor nearest you and its spring post to your right. Z is measured from the top of either deck. All shafts sit flush underneath at Z = −8.

1. **Join the decks.** Tap the eight 3.4 mm side holes for M4. Butt the straight edges together on a flat surface. Fit a splice strap above each side with its two pairs of holes aligned. Start all eight screws. Keep the shafts collinear in top view. From the escape axis toward you, the next two axes are 100.95 then 110.55 apart. Aim within 0.15 mm on each distance. Tighten evenly without bowing the decks. Support both ends when carrying.
2. **Prepare the motor.** Tap the two outer post pilots and the two winding hub pilots for M3 before installing bearings. Provide 10 mm usable thread in the post and 8 mm in the hub. Brush away chips. Set the 5 × 60 shaft perpendicular to the deck. Confirm it tops out at Z = 52 before fixing. Dry-fit everything first.
3. **DriveGear.** Seat two 625 bearings flush with the ends of the central boss. Align them on the shaft without preloading. Fit the 13 mm sleeve, gear flat face down and high boss up, then the 1 mm shim. Fit a second pair of 625 bearings flush in the WindingHub, then slide it on with its tapped holes up. Add the keeper with 0.4 mm end play. Before adding the spring, both groups should spin independently when the drive pin is out.
4. **Spring.** The printed spiral runs clockwise from hub to outer post seen from above. Lay its relaxed seats at Z = 48. Stack LiftRing and Winder over the hub. Line up the small offset holes through all four layers using the drive pin. Viewed from above at rest the offset hole is at twelve o’clock, the arm points 10° below horizontal right and the square grip points up out of the assembly. Secure with the M3 × 25 pair. The cap called Bank sits on the outer tab and takes the M3 × 30 pair. Tighten just enough to seat the clamps without distorting the strip. Check the arm clears the spring and approaches the side of Bank at rest.
5. **Clutch test.** Keep the spring relaxed. Turn the gold gear gently until a socket aligns, then lower the pin until the head sits flat. Verify 9 mm engagement. Lift it 14 mm to disengage, or withdraw it completely. Check all 18 sockets before loading. Use a straight 3.4 mm hand reamer through the assembled upper guide if needed, with the pin removed and the lower gear out of the way. Never enlarge the 3 mm bearing bores.
6. **Transfer stage.** Bond TransferPinion to the raised central boss of Transfer on a straight mandrel. Pinion bottom Z = 13, top Z = 21. Keep the two bores concentric and free of glue. Install a 623 bearing flush in each end. Install a 30 mm shaft at the middle drive axis, 3 mm thrust sleeve, transfer group with pinion up and narrow keeper. The upper 16-tooth pinion meshes with the 168-tooth DriveGear.
7. **Escape stage.** Bond EscapePinion to the underside of EscapeWheel with bores aligned. Install 623 bearings flush at the bottom of the pinion and the top of the wheel. Use the other 30 mm shaft, a 3 mm sleeve and narrow keeper. The pinion meshes with the 152-tooth Transfer. Test with the clutch disconnected. Roll the train gently through complete revolutions and check for tight spots, scraping, tilted shafts or rubbing sleeves. A single tight tooth can stop the mechanism. The final gear orientation follows the teeth as you lower each part. Do not force an indexed position.
8. **Escapement.** Install the original wheel dowels, pallet, balance and small spring following the included bench/README.md steps 1–7 for the shared parts only. Use the shaft and spacer table in bench/fit-guide.svg. Skip that manual’s barrel, cord, sheave and weight instructions. At the starting position one wheel pin is about 42° counterclockwise from right. Confirm alternate catches with light forward pressure before winding.

## Wind, run and reset

- **Secure the grip before lifting the pin.** Hold it throughout winding. Keep fingers clear of the gear teeth and arm sweep. Never release a disconnected wound hub. Turn the grip clockwise as seen from above. The arm is an indicator and travel stop. Do not pull on its tip or use the stop to force alignment.
- Begin with 60° and guide the hub back slowly by hand with the clutch open. Check that turns stay separate and the spring returns flat. Increase in stages. If using a force gauge at 100 mm radius, the model predicts about 0.41 N at 100° and 1.29 N at 320°. Stop for any rubbing, buckling, permanent set, white marks or cracked roots.
- At full wind the arm points **30° above horizontal right**. Do not exceed 320° from relaxed. Ease back to the first aligned gear socket. The 20° spacing gives a practical 300–320° starting wind. Lower the pin fully and transfer torque gradually. The first demonstration starts with the balance turned about 10° counterclockwise. Give it a gentle start if needed.
- To rewind after a stall, take up residual torque with the grip. Lift the pin, turn only until the arm reaches the same full-wind mark and re-engage. Do not add 320° to the remaining wind. The clutch is manual and has no automatic ratchet. For storage, hold the grip, remove the pin and guide the spring to neutral.

## Validation boundaries

FreeCAD checked 80 solids and 51 poses. Separate checks sampled the involute profiles over a tooth pitch at three center distances, both clamped roots, axial clearance and clutch travel. Every part sliced without a plate warning. The mainspring had a continuous outer path over 2.57 m on every layer. The beam model estimates peak nominal ribbon strain below 0.8% through 340° with local concentrations omitted. This extra numerical sweep is not a winding instruction. No model proves that a printed spring will tolerate this strain over many cycles.

The full nominal simulation uses constant mesh ratios and estimated losses. The clutch movement at the start of the viewer is an assembly illustration. The playback then follows simulated escapement contacts. See the included JSON reports for assumptions, sensitivity trials and additional compliant gear tests. No physical print, calibration or wear test has been performed.
