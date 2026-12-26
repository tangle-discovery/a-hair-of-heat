# The first map exposed a wrong speed trend

The largest primary miss was 0.939 kg/s against 1.149 at 40% speed and ratio 1.4. At that same ratio, going to 110% speed raised the old forecast to 1.029 while the experimental trace fell to 1.064. One multiplier for the throat area cannot reverse the trend. The model would need 22% more effective area at the first point but only 3% more at the second. At ratio 2.2 and 110% speed the sign of the error reverses. The supplementary rotor showed the same pattern.

Here is what we changed **after seeing the answers**. This is a fit. Run `python refit.py` to reproduce [the residuals](../blind/refit.csv) from [the first test](../blind/opening.md). Error columns use signed relative percent for flow and signed points for efficiency.

| Calculated RMS miss at covered points | First forecast | Nozzle alone | Fit |
|---|---:|---:|---:|
| Untwisted flow, % | 10.48 | 2.65 | 2.35 |
| Untwisted efficiency, points | 7.62 | 7.62 | 0.94 |
| Twisted flow, % | 10.65 | 2.84 | 2.42 |
| Seal flow, % | 11.44 | unchanged | 2.10 |

## What we can diagnose

The old ellipse made pressure ratio too influential at low speed. Replace it with the mass flux of an isentropic air nozzle, limited at Mach one. Normalise by the flux at the disclosed design ratio. At 40% speed and ratio 1.4 this alone brings flow to 1.111 kg/s. The air relation uses γ = 1.4 and R = 287.05 J/kg/K, modelling assumptions. For pressure fraction z equal to the larger of 1/r and the critical fraction, the flux scales as √[7(z^(2/1.4) − z^(2.4/1.4))]. The full-stage total ratio stands in for nozzle total-to-static ratio. The proxy remains subsonic at 1.4 and reaches its limit at 1.893. It cannot locate a sonic surface in either row. At 70% speed the experimental flow still rises from 1.090 to 1.216 kg/s between ratios 1.4 and 2.2. A flat choke cap beginning at 1.4 would miss that change.

For a check on deviation, insert observed flow, total efficiency and absolute angle into the exit annulus continuity equation. Assume uniform flow and no blockage. On the subsonic branch the calculated relative angles span −55.2° to −57.8° versus −58.3° assumed. Exit Mach numbers span 0.26 to 0.75. These small angle changes do not explain the wrong slope of the original mass formula, which never used exit angle. Blockage and effective area enter as a product. The plots cannot separate them.

## Transfer frozen before the new measurements

For speed fraction n and normalised flux x, multiply flow by 1 + (1−n)[0.02440 + 0.20630 max(0,1−x)]. Fit these two constants by least squares on the five first untwisted cases. Apply the same correction to the new index design flow 2.27 kg/s. The reported throat shortfall is already in that flow. Charging it twice would bias the result.

For normalised blade speed divided by ideal spouting velocity b, fit efficiency as design efficiency times [1−k(b−1)²]. The fitted k is 0.870 below design and 0.0119 above. Only one point sets the upper coefficient. The wide angle band reflects the missing second-stage geometry. Assume axial design discharge and relative angle −56° from the first fit. Estimate axial speed ratio by mass flow times outlet total specific volume relative to design. Use the relative triangle to obtain absolute angle. These angle assumptions are guesses.

For the seal keep the [Hodkinson carry factor](https://www.mdpi.com/2076-3417/13/12/6863) and replace 0.65 by 0.72124 − 0.09455 ln[(gap/pitch)/0.09], fitted on all six first seal points. Transferring this to thirteen teeth is a guess. The new gaps, target quantities and scoring are locked in [selection.md](selection.md). Bands are guessed ±32% seal, ±9% flow, ±8 efficiency points and ±22°. They never enlarge the scoring limits. The two new reports remain unopened pending a public link. The first public preregistration requirement fails.
