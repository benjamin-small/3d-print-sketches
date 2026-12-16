# Can I print Orbit v5 in PETG?

**Start with the [first plate](Orbit-v5-first-plate.3mf).** The H3C profile with a 0.4 mm nozzle can slice every part, including the two printed springs. The biggest unknowns are how much torque the tall spiral retains under load and whether the gear train turns freely enough to use it. This is a printable prototype with no physical test results. The [assembly guide](../README.md) lists the steel shafts, pins, bearings, spacers and screws needed.

![First plate and gear test key](first-plate.png)

## Set up Bambu Studio

Import at 100% in millimeters. Keep all 11 pieces in their relative positions on one plate. The model-only file measures 214 × 230 × 10 mm. It contains no printer settings. Set the machine and material to match the actual nozzle, plate and spool. The validated slice uses these settings.

| Setting | Reference slice |
|---|---|
| Machine and material | H3C, 0.4 mm standard flow, Bambu PETG Basic, textured PEI |
| Process | 0.20 mm Standard, Classic wall generator, 4 wall loops |
| Outer wall | 50 mm/s, 0.42 mm line width |
| Infill | 95% Grid. Use 15% Grid only for the two production decks |
| Support and brim | Off |
| Compensation | Stock 0.15 mm elephant foot, zero XY hole and contour compensation |

The first plate sliced at **83.38 g and 2 h 48 min**. For a smaller first step, print just **Coupon.3mf** at 15.82 g and about 33 min. Use dry filament per the spool instructions. If your material is PETG HF or another brand, use its own profile and repeat the checks. Inspect the preview for missing teeth, strings across the spring and disconnected paths. Check the first layer and let the plate cool before removal.

## What to measure

**1. Bearing fits.** Test actual bearings and shafts before machining any holes. Hold the coupon notches left. On the small coupon use the [hole key](../bench/fit-guide.svg). On the large coupon read the dimensions in the assembly guide. The center column has the design sizes. A 623, 625 or 608 should seat squarely and spin freely without rocking. A pin should slide without obvious tilt. A 0.12 mm diametral allowance is just 0.06 mm per side. Record the column that fits. Clear a first-layer lip before adjusting a bore. If the center holes fail, resolve the cause before printing the plates. Whole-model scaling changes the gear centers.

**2. Gears.** Lay the 122 mm bar flat. Use two straight 3 mm shafts. Put one through the isolated end hole as the pivot for a toothed arm. Match its small dots to the pinion. Put the second shaft through the pinion and its corresponding hole. Hold both shafts square. Align the teeth near the middle of the arc and roll gently back and forth. Keep clear of the cropped end teeth. Re-index the pinion by a few teeth and repeat to check its full circumference.

| Dots | Pair | Distance to other hole | Pinion tip width |
|---:|---|---:|---:|
| 1 | Sun and planet | 72.00 mm | 0.546 mm |
| 2 | Transfer and cage input | 105.75 mm | 0.610 mm |
| 3 | Drive and transfer pinion | 110.55 mm | 0.547 mm |

Measure across the outsides of both shafts and subtract one shaft diameter. The production profiles were checked over ±0.15 mm of spacing. Look for smooth motion through several teeth with some backlash, no skipping and no need to spread the shafts. If it binds, check first-layer flare, seams, stringing, hole fit and shaft spacing. The samples use the real tooth profiles at 3.2 mm face height with simplified hubs. They cannot test full-wheel warping or runout.

**3. Timing spring.** The small spiral is the production part. Check both faces for unbroken lines and clear spaces between turns. It should lie flat and return to its original position after a gentle movement. Keep an undamaged one for the build.

**4. PETG bending and creep.** The strip screens the same 3 mm bending thickness as the mainspring at a reduced 10 mm height. Clamp the 25 mm wide-end section up to the shoulder. Set the free beam horizontal, with its 3 mm dimension vertical and 10 mm dimension across. Take a zero reading. Hang a total of 100 g, including its sling, exactly 100 mm from the clamp edge, 5 mm from the tip. Measure vertically at the load, with a catch underneath. Stop for slipping, cracking or whitening.

The small-deflection cantilever estimate is about **8.1 mm** at the assumed 1.8 GPa modulus. It uses F L³ / (3 E I), with I = 10 × 3³ / 12 = 22.5 mm⁴. Record actual thickness and width because bending stiffness depends on thickness cubed. For the nominal dimensions the apparent modulus in GPa is about 14.53 divided by deflection in mm.

| Record | Result |
|---|---|
| Spool, room temperature, measured width and thickness | |
| Deflection after 10 s, 10 min and 60 min | |
| Residual bend 10 min after unloading | |
| Working coupon columns and three gear checks | |

A steady increase under load indicates creep or a slipping clamp. Recheck the setup. If the strip keeps a bend or the spiral shows damage, pause before a loaded build. [Published printed-PETG creep measurements](https://pmc.ncbi.nlm.nih.gov/articles/PMC12349189/) support checking time-dependent behavior. Constant-load deflection cannot directly predict torque loss in the wound spiral. The straight strip also misses the roots and the tall print's stability.

## When to continue

Only proceed when the fits and gear tests work and the spring returns freely. The full production set alone is about 1,092 g and 32 h 02 min. If you use the first plate and skip its two coupons and timing spring in the production set, budget **about 1,124 g and 33 h 05 min** before retries. Allow more than one 1 kg spool. Keep the remaining production files separate.

Check both decks on a flat surface. MotorDeck spans 234 × 237.3 mm and fits inside the 330 × 320 mm print area in the H3C profile. Check placement and first-layer adhesion in your own preview. Roll the assembled train before installing the fork. Print the 214 g mainspring last. Use the staged winding procedure and guarding in the assembly guide. The 320° simulation is a design point. A physical one-hour run still requires a timed test.

## Digital evidence

Bambu Studio sliced all 24 production models individually plus the first plate. The smallest pinion tip is only about 1.3 nominal outer lines across. A radial check of all 2,040 tooth and layer combinations across the three production pinions found all tips represented. With nominal line widths, the planned first layer is recessed about 0.15 mm and later layers reach within 0.003 mm of target radius. These numbers describe programmed paths only. They say nothing about achievable printer precision or exact flank shape. Both spring slices have a continuous outer path on each layer. See [plate evidence](first-plate.json) and [production slices](../slicing.json).
