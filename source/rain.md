# When the first drop matters

The two shafts can balance with a lower oxygen fire if the gas expands more. It also comes out colder. At one end of the turbine an assumed cold patch just 5% below the inlet mean makes the difference between practically no spontaneous fog and a substantial liquid fraction in the calculation.

For a redrawn throat at the specified 230 bar chamber and 10% shaft reserve, the calculated equilibrium dry limit with that patch is **517 to 547 K**. The real-fluid mixture calculation gives 536 K. Without the patch the range is 502 to 524 K. The 593 bar pump cap binds at ratio 2.093. The prices for the original throat describe a different constraint.

If equilibrium fog is admitted and the metal stays warm, a guessed wetness loss at the cap gives **502 to 508 K** with the patch, counting the patch as if it filled the whole stream for the loss. Only 0.65 to 6.31 K of that is lost work from liquid. Neither erosion nor deposition is priced. That makes fog a possible toll.

On a gas-exposed surface, cooling can turn that toll into a wall. At the cap the model gives 464 K for warm metal in the patch, dry against a 443 K dew point. If cold-side conductance is a tenth of hot-side conductance it gives 437 K and water. At twice the conductance it gives 246 K and ice. These couplings and contact with wet gas are guesses. The coldest permissible fire with dry metal is still conditional on where that gas goes.

All temperatures and ratios here are calculations with assumed inputs. The spread is between models, without a probability attached. The nozzle checks, carrier-gas transfer and the unknown wall coupling matter. See the attached tables for the cases.

## Three different lines

The coloured lines are separately calculated bounds on **inlet** temperature. The gas beside the blade is colder. Use the power line and whichever restrictions actually apply. The dry envelope is the highest of those lines at each total pressure ratio, then the lowest point along that envelope up to the pump limit. This comparison keeps the original span, guessed bypass, booster and nominal turbine efficiency. The hotter parent with an inferred fixed throat cannot simply slide along the redrawn curve.

| Calculated minimum or threshold | Mean path | With a 5% cold patch |
|---|---:|---:|
| Partial pressure and pure water | 524.43 K | 546.95 K |
| Helmholtz mixture and compressed liquid | 515.07 K | 536.31 K |
| Peng–Robinson gas and compressed liquid | 501.75 K at pump limit | 516.93 K |
| Homogeneous cloud at one ppm, Helmholtz gas | 501.75 K at pump limit | 514.84 K |
| Warm exposed metal only, before liquid loss | 501.75 K at pump limit | 501.75 K at pump limit |

For the last two rows, liquid permitted in the stream can still cost extra work. Across guessed conductance ratios from 0 to 0.4 the cold patch gives the following metal-only limits. Each entry is a calculated power-line crossing before any wetness penalty. The range is across three property models. For simultaneous dry gas and dry metal take the stricter bound within each model.

| Cold-side / gas-side conductance | Helmholtz | Range, K |
|---|---:|---:|
| 0.05 | 501.75 | 502 to 507 |
| 0.10 | 511.76 | 502 to 523 |
| 0.15 | 527.42 | 505 to 540 |
| 0.25 | 561.75 | 535 to 576 |
| 0.40 | 617.74 | 586 to 635 |

The result changes direction between the third and fourth examples. Cooling moves the metal limit above the equilibrium limit. For stronger cooling there may be no dry solution in this envelope. If the wet gas never contacts that cavity the deposition calculation does not apply.

## What is calculated

* The power line is a fresh two-shaft balance at each ratio. For dew isotherms, solve composition, cross flows and fuel torque again at the specified oxygen temperature, allowing oxygen torque surplus. Compare vapour partial pressure with pure saturation pressure, or vapour fugacity with liquid water fugacity at local pressure. The two real-gas branches change the fugacity law on the same Helmholtz streamline. They share the pure liquid model. Dissolution of oxygen in the liquid is omitted. The [Neichel and Franck comparison](https://publikationen.bibliothek.kit.edu/270034123) at 523 and 573 K in the first trial concerns a different composition, about 80 and 130 K above the 443 K surface dew example. It does not settle the extrapolation.
* At the 105 mm mean radius and 34 mm span, invert static enthalpy plus velocity head to stagnation enthalpy at the same entropy. Axial velocity follows continuity and tangential velocity follows Euler turning, zero exit swirl assumed. A guessed smooth cubic distributes turning, work and log pressure drop along 46 mm, with 6% of log pressure drop in the stationary row. Integrated flight time is 0.876 ms in the patch at the cap. The patch keeps the mean composition. This is a solved one-dimensional path with assumed loading. It omits tip vortices and wakes. The peak saturation ratio was at the exit for all four ratios checked by rainpath.py. Perfect-gas nozzle mass flux and static inversion errors were below one part in ten billion.
* Birth uses classical capillarity with critical radius 2σv/(kT ln S) and the isothermal rate in [Kim and coauthors, equation 18](https://www.ncnr.nist.gov/programs/sans/pdf/publications/0326.pdf). Surface tension follows [IAPWS](https://iapws.org/technical-guidance/release/Surf-H2O). Hill moments per kg obey dMᵢ/dt = J r*ⁱ/ρ + i G Mᵢ₋₁ for orders 0 to 3. Liquid fraction is 4πρₗM₃/3. Each step adds new drops then translates all radii at a common rate G evaluated at the number mean radius. Growth uses a [Young heat resistance](https://www.mdpi.com/1996-1073/10/12/2033) with unit accommodation and correction coefficient, approximate subcooling RᵥT² ln S/L and guessed transport properties. Vapour depletion and latent heating reduce supersaturation. Steps are limited to available condensate. No nuclei on dust, binary diffusion, re-evaporation, slip, impact, wet-flow pressure feedback or heterogeneous barrier are resolved. Steam theory in dense oxygen is a substantial extrapolation.
* The assumed one ppm threshold measures mass, with no optical criterion. Varying surface tension by ±5% moves the calculated patch onset from 513.01 to 516.58 K. This is a sensitivity interval only. Unknown nuclei could move the onset back toward equilibrium. At the cap, before wetness loss, refining from 320 to 640, 1,280 and 2,560 time steps and doubling the path resolution gave peak liquid fractions of 0.763%, 0.791%, 0.801% and 0.806% in the patch. The two finest onset pressures were 303.38 and 303.41 bar. On the mean path the calculated liquid fraction stayed below 10⁻¹⁹. Droplet counts there are numerically poorly resolved.
* For the wet estimate, debit absolute efficiency by 0.25 to 1 times liquid mass fraction. Resolve torque and liquid fraction to mutual consistency at the pump limit. The penalty is a guess inspired by [steam turbine work](https://www.euroturbo.eu/paper/ETC2011-037.pdf#page=9). Equilibrium reduces water inventory and heats the gas by Lw/cₚ. Counting all gas as cold is an upper exposure case. A second test uses the moment calculation, varying the cold share from zero to all. That yields 501.75 to 505.81 K. At 10% cold share it gives 501.87 to 502.21 K. The replay uses the latter case, with 0.791% liquid locally. The dotted arc locates an assumed cold patch. Its azimuth and width are invented. The plume is an illustration keyed to that history. Only onset time and liquid content come from the calculation. The path of the plume, its opacity and the sizes and locations of beads on the cooled surface are guessed. The replay slows down near the first part per million. The time label follows the calculated path. Uniform cooling is a stress case for loss, without remixing to conserve a prescribed mean.
* The initial film balance divides flux by guessed gas-side conductance 5 kW/m²/K. Solve (Tgas + 60 − Tw) + g(Tcoolant − Tw) + (Y − Ysat)₊ L/cₚ = 0. The 60 K recovery rise is assumed. The mass transfer analogy assumes Lewis number one. Include heat of fusion where the local wall crosses the [IAPWS ice Ih melting line](https://iapws.org/technical-guidance/release/MeltSub). At the cap the calculated melt point is 271.23 K. The cold face at g = 2 to 5 spans 246 to 178 K, all ice in this initial exposure screen. Below 370 K use ideal surface vapour and below 300 K neglect its residual content. Pure water, no growing insulation, drainage or pressure gradients. These are initial fluxes. Neither a permanent layer nor dry exposed metal has been demonstrated.

## Two nozzle checks, no fitting

1. The ordinary water observation in [Kim and coauthors, tables 4 and 6](https://www.ncnr.nist.gov/programs/sans/pdf/publications/0326.pdf) gives 229.76 K, 600.7 Pa of water vapour, S = 44.3 and measured J = 6.6 × 10²² m⁻³ s⁻¹. With guessed liquid density 980 kg/m³ and extrapolated surface tension, the calculation gives 1.83 × 10²², low by a factor of 3.60. It passes the factor-of-ten check for this point only. The heavy-water series would need isotope properties.
2. [Azzini and Pini’s 100.7 bar, 615.2 K steam test 18C](https://doi.org/10.1088/1742-6596/821/1/012008) shows a measured pressure rise near 42 bar. Their unadjusted calculations put it near 62 bar, 20 bar early. Our dry isentropic history with assumed logarithmic pressure rates 2,000, 8,000 and 32,000 per second reaches one ppm at 45.21, 44.21 and 42.91 bar. Those are 3.21, 2.21 and 0.91 bar higher. The threshold and the pressure rise are different observables. Our model cannot predict the pressure rise and cannot claim a smaller error on it.

## Repeat the screen

With the balance dependencies, run rainpath.py, boundaries.py, moments.py, delay.py, fog.py, rainplot.py, then exhibit.py. Inputs and coefficients are in those files, which write tables under rain. Inspect minimum.csv, delayed_min.csv, drywall.csv, wet.csv and kinetic_cost.csv before using the animation. Geometry SHA-256 is 75fcca448bd53b7c8c94fb6d5a2a628a3319a7e2f4d6eeaedf858883b31fb0c9.
