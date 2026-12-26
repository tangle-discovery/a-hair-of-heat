# Four more ways to pay for a loss

All prices are calculated changes in the oxygen fire, in kelvins. The first column holds the parent’s inferred throat. The other holds the turbine pressure ratio at 1.75 and allows a different throat. Neither reoptimises for dew.

| Change relative to the same case | Original throat | Redrawn |
|---|---:|---:|
| Booster from 8 to 20 bar | 5.46 to 15.84 | 5.97 to 17.74 |
| Booster from 8 to 40 bar | 14.35 to 41.28 | 15.82 to 47.19 |
| One extra µm of blade roughness | 0 to 16.38 | 0 to 21.02 |
| Vane trailing edge 0.10 mm thicker | 0.29 to 2.65 | 0.37 to 3.38 |
| Housing bypass up one percentage point | 3.99 to 4.12 | 5.04 to 5.27 |

Every pair solves both shafts again. The endpoints span specified scenarios, without a coverage probability. The cold inlet, jacket heat and pump efficiency stay as in the balance. The baseline oxygen turbine efficiencies are guessed at 76.5%, 78% and 79.5%. The boost comparison replaces a single lift with two lifts to the same required discharge, allowing the loop to rematch. Booster efficiencies of 35%, 45% and 55% are guesses. At 45% and nominal turbine efficiency the 20 bar lift costs 9.48 K at the inferred throat and 10.47 K redrawn. No inlet sufficiency claim follows.

For one micron, carry the commission’s full zero to three absolute efficiency point uncertainty. The [Bellucci and coauthors steam-stage study](https://re.public.polimi.it/handle/11311/977949) identifies a useful comparison, but there is no verified roughness conversion here. A micron of arithmetic roughness need not be a micron of equivalent sand grain. Efficiency at the engine Reynolds number remains unvalidated. The 0.06 to 0.50 point vane debit is a guess for wake loss. This deliberately leaves effective throat blockage unchanged. Neither number is a measured surface law.

For a joint, increase bypass from 1.5% to 2.5% of oxygen-rich gas. Debit the diverted fraction of turbine work, retaining that mass downstream. Gas escaping the entire engine would require a separate mass balance. The daily game uses the same first-order work conversion at nominal efficiency and a sampled leak. It is a comparison of guessed faults.

Run extras.py with the balance dependencies. penalties.csv gives all 78 pairs. For roughness and vane edge, dose is absolute efficiency decrement at the indicated change. For boost it is intermediate pressure in bar. For housing it is added bypass fraction. The largest scaled residual of a changed case is below 9 × 10⁻¹⁰. Geometry SHA-256 is 75fcca448bd53b7c8c94fb6d5a2a628a3319a7e2f4d6eeaedf858883b31fb0c9.
