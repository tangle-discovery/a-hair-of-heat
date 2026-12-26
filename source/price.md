# How much heat fits in a hair?

Pull the ring from a guessed running clearance of 0.24 to 0.32 mm. This adds one 80 µm strand. The 34 mm blade height is the original radial span. The 21 mm example would give a different sensitivity. The three provisional calculations disagree, so the headline spans the lowest and highest of all 10,000 paired draws across all three methods. This is a scenario range. It has no measured coverage. Efficiency at this Reynolds number is unvalidated.

| Calculated increase | Inferred original throat | Redrawn at ratio 1.75 |
|---|---:|---:|
| Labyrinth bypass alone | 1.53 K | 2.58 K |
| Restriction and re-entry | 1.63 K | 2.80 K |
| Static slope transfer | 0.37 K | 0.47 K |
| All draws, all models | 0.18 to 3.46 K | 0.23 to 5.82 K |

All three start from the same 1.5% bypass at the guessed reference gap. Only the change is priced. The shroud is present in both cases. Its windage does not enter a second time. Values are alternatives and must never be added. The following are screening models. The independent field comparisons below have yet to establish convergence.

* Labyrinth. Use the [Hodkinson law, equations 2 and 3](https://www.mdpi.com/2076-3417/13/12/6863) with annular area 2πrg, upstream pressure P and local ratio q. Flow is area × P × discharge coefficient × carry factor × √[(1−q⁻²)/((N+ln q)RT)]. Use three teeth, guessed 6 mm pitch, guessed gas constant 263 J/kg/K and turbine inlet temperature. Apply the change in lost mass fraction to work once. The first seal test failed three points. No post-test fit was used for this engine estimate.
* Restriction and re-entry. Assume each of N teeth dissipates its share of pressure drop. Mass flow is area × jet coefficient × √(2ρΔp/N) using inlet density. For each extra kg/s charge lost wheel work plus half the square of the velocity mismatch at re-entry. Divide the lost power by core flow times isentropic drop for the equivalent efficiency debit. This incompressible estimate omits swirl transport between teeth.
* Static slope. [Haas and Kofskey, printed p. 2](https://ntrs.nasa.gov/citations/19770025138) report an earlier near-impulse result. Assume an absolute 0.31 point per 1% of span and transfer it to total efficiency with an uncertain multiplier. The earlier wheel's leaked fraction is not on file. This cannot establish leaked-share similarity.

The two leakage estimates assume a local pressure difference equal to a fraction of the total stage difference above the 253 bar outlet. Nominal fraction 0.35. The velocity mismatch is taken as a fraction of seal speed. The original nozzle area is inferred from the parent drawing's cycle point. It was never measured.

## What the band covers

Each pair uses identical guessed inputs except for the gap. Independent uniform draws use pressure fraction 0.15 to 0.55, discharge coefficient 0.50 to 0.86, jet coefficient 0.52 to 0.84, velocity fraction 0.25 to 0.90, slope multiplier 0.5 to 2, baseline turbine efficiency 0.765 to 0.795. Nominal coefficients are 0.65, 0.68, 0.575 and 1. Read the CSV for each interval and the 5th and 95th percentiles. The effective pressure fraction is shared, so these estimates do not meet the independent-method gate.

## What runs when a finger moves

The offline reference solves both shaft balances, two burner energy equations and a flow or ratio constraint. Eliminate the other unknowns by solving those equations at a grid of efficiencies. Fit the required efficiency debit as a polynomial of inlet temperature. The browser solves that remaining equation by Newton iteration for every change and refuses extrapolation. It reuses the baseline local gas state in the seal estimates. At held-out efficiencies the worst temperature error against the reference was under 0.00002 K. That measures the reduction error only. Run python response.py and node sample.js from the source folder.

## The finest stage grid changes the answer

The stage grid check failed. The last conditional estimate changed by **195%** of its fine value between the two finest grids. Even the means of the last five reports changed by 89%. For the same change from 0.24 to 0.32 mm, [MULTALL](https://sites.google.com/view/multall-turbomachinery-design) gave 1.487 and 1.489 kg/s extra leakage at about 100,000 and 200,000 cells. Yet the efficiency loss was 0.315 and 0.456 points. At the second of those grids the mass imbalance changed by 0.324 kg/s. At 399,168 cells added leak was 1.490 kg/s, but the efficiency loss fell to 0.156 points. The last fixed-work price fell from 2.57 to 0.87 K. The fine-grid shaft power change was +25.15 kW and the change in the energy defect was −65.20 kW. That is large compared with the difference we are trying to measure. This analytical trial blade row delivered about 27 MW against the 21 MW target.

The independent [OpenFOAM](https://www.openfoam.com/) calculation now has three matched pairs. At 13,191 cells, widening the gap adds 2.344 kg/s. The extra entropy production splits almost equally between the seal and downstream mixing. The combined loss is 0.418 points. Counting the leakage again would charge it twice. Multiplying by the local slope gives 2.69 K. Rematching both shafts gives 2.71 K at fixed ratio or **2.13 K at the inferred original throat**.

The last grid change in that local estimate was 1.61%. The sequence turned back on itself. This does not establish a 15% error bound. Smooth channel friction was 11.4% low, the median fine-grid housing y+ was 713 to 987, and the local pressure split is guessed. The whole-stage calculation lost much less work on the fine grid. Neither method resolves the physical price to a narrow band.

For a common comparison, transfer each of these whole efficiency changes once through the nominal coupled response with the original guessed 1.5% bypass already in the reference. This holds the field loss fixed when changing the throat, an untested approximation. Numbers below are calculated from the printed losses by subtracting balance(kind,0) from balance(kind,loss) in price.js.

| Pilot pair | Inferred original throat | Redrawn |
|---|---:|---:|
| Stage coarse | 1.60 K | 2.04 K |
| Stage medium | 2.33 K | 2.96 K |
| Stage fine | 0.79 K | 1.01 K |
| Swirling cavity, 2,525 cells | 2.16 K | 2.74 K |
| Swirling cavity, 5,798 cells | 2.16 K | 2.75 K |
| Swirling cavity, 13,191 cells | 2.13 K | 2.71 K |

Run `node transfer.js` for the six pairs in transfer.csv. At the finest grids, the separate slope transfer, stage and cavity give 0.37, 0.79 and 2.13 K at the inferred throat. Their spread exceeds half the middle value. These are comparison points within the provisional spread. Transferring an efficiency change into the two-shaft balance differs from the stage report's constant specific work calculation and the cavity report's local derivative. The grid requirement remains open. Stage and cavity inputs have separate generator digests in their reports. Only the layout and nominal seal dimensions are shared with the exhibit.

## Does running longer change the price?

I repeated the coarse pair from the same starting field. At step 2,400 I recovered the original 1.787 K at fixed work. At step 4,000 this became 1.606 K. The extra leakage hardly moved, from 1.4871 to 1.4887 kg/s. The last five estimates at that checkpoint still ranged from 1.606 to 1.873 K. Their spread was 16.6% of the latest estimate. The mass errors were 0.120% and 0.261%. The pressure field and the delivered power are still changing. Further iterations on this grid cannot on their own resolve the disagreement between grids. See stage/extended/c_pair.csv, generated with drift.py and extend.py.

## Where the pressure goes

The seal sees only part of the stage pressure drop. Shifting the guessed local total pressure from 365 to 415 bar on the coarse grid changes the one-hair price from **1.60 to 2.74 K** at the inferred throat, or 2.03 to 3.49 K redrawn. Changing the swirl separately from 210 to 270 m/s lowers those prices from 2.36 to 1.92 K and 3.00 to 2.45 K respectively. Measuring the pressure split would do more for this local model than refining the mesh again.

| Gap in mm | Local leak in kg/s | Inferred throat, K | Redrawn, K |
|---:|---:|---:|---:|
| 0.08 | 1.578 | −4.07 | −5.17 |
| 0.16 | 3.546 | −2.10 | −2.66 |
| 0.24 | 5.752 | 0 | 0 |
| 0.32 | 8.132 | +2.16 | +2.75 |
| 0.40 | 10.621 | +4.35 | +5.54 |

These are the five 5,798-cell reference-grid comparisons, with gap cells added or removed. The open and solid circles on the chart show the inferred throat and redrawn cases. All calculations use signed flow. The narrowest case has 0.029 kg/s moving backwards at the inlet. Rounding each fin edge to a guessed 0.05 mm radius raises the baseline loss by 0.166 points. The local derivative prices that at 1.07 K. The extra hair then costs 2.14 K at the inferred throat instead of 2.16 K, with each compared to its own baseline. Windage is already present in both. The calculated reference wall work at 0.24 mm is 63.3 kW, about 1.4 K at 6.44 K per point and 29.15 MW ideal. The guessed 2 to 5 K absolute shroud charge is not added.

The 19 cases in seal/rematch.csv transfer a local loss into the same work balance. Each case compares with the 0.24 mm row of its own family. The pressure and swirl changes were tested separately. There is no joint uncertainty law.

## Why more power can still mean a loss

The fine calculation appeared to gain 25.15 kW when the gap grew. It also admitted more gas. Split the power change exactly into mean work per kilogram times the change in inlet flow, plus mean inlet flow times the change in work per kilogram. The former contributes **+74.82 kW** and the latter **−49.67 kW**. Every kilogram does less work. More kilograms hide the loss.

As a diagnostic, multiply the specific work change by the same 363 kg/s on each grid. From coarse to fine this gives −85.55, −129.72 and −48.93 kW. Rescaling after the solve cannot enforce common pressure and flow inside the calculation. No narrower band follows.

The 65.20 kW change in energy imbalance also needs care. Shifting the zero of enthalpy to the pair's mean outlet changes that difference to just 0.29 kW in magnitude. A closed mass balance would make the choice of zero irrelevant. Neither figure is an error bar. All three pairs fail mass conservation. See round-two/audit.csv and the six stage reports.
