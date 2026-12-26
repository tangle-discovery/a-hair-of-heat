# The first drop changes what efficiency buys

A calculated benchmark for the [Engine Teams oxygen shaft](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c). This is an isolated comparison. It fixes the gas flow and treats its power as pure oxygen. It does not certify either shaft as a complete engine or establish a safe temperature.

The moment that changed the calculation was letting the pressure ratio move. One extra point of turbine efficiency saves **6.24 K** at the original crossing if the ratio stays fixed. When both the old and new cases have to avoid equilibrium fog, it saves just **1.08 K**. The exhaust has to stay warm enough. That constraint pushes the optimum to a lower ratio.

| Calculated quantity | Result |
|---|---:|
| Inlet for a ratio of 1.75 without boost | 537.61 K |
| Same without reserve | 491.78 K |
| Boost to 20 bar, with reserve | 548.46 K |
| Boost to 40 bar, with reserve | 566.45 K |
| Ideal partial pressure dry corner with 20 bar boost | 524.74 K at 1.87718 |
| Same after a point of efficiency | 523.66 K at 1.84308 |

The calculated booster prices relative to the first row are 10.85 and 28.84 K. The supplied 541 K estimate differs by 3.39 K. Using 90 K inlet liquid and sequential isentropic pump work with the enthalpy left by each actual stage makes the calculation reproducible. The full original pump model is not on file. No uncertainty band or dry-metal conclusion follows from this single case.

## Check on a different turbine

The [RD-170 figures](https://www.lpre.de/energomash/RD-170/index.htm) give 189.3 MW at 1,672 kg/s, 772 K, 50.9 MPa, ratio 1.94 and efficiency 0.79. Pure oxygen with [CoolProp](https://coolprop.org/fluid_properties/fluids/Oxygen.html) gives 180.60 MW, 4.60% low. Constant heat capacity ideal gas gives 161.95 MW, 14.45% low. The actual gas is not pure oxygen.

## What was held fixed

All trial assumptions are guesses from the brief unless identified. Turbine work is the 363 kg/s flow times the fraction passing the rotor, times efficiency, times the isentropic enthalpy drop. Demand is 1.10 times the pump work at 379.5 kg/s. Each liquid rise uses the isentropic enthalpy rise divided by efficiency. The assumed booster sees liquid at 8 bar, has efficiency 0.45 and hands it to the main pump. Both the main pump and the turbine have efficiency 0.78. Bypass is 1.5%. The pressure after the turbine is 253 bar. Pump delivery is 1.12 times turbine inlet pressure, with 4% of liquid raised further if needed for the 459 bar fuel side. A guessed 4.5 mole percent water sets an ideal partial pressure at exit. The numerical zero of both power error and exit superheat gives the crossing. Ideal gas constants used for the check are guessed 1050 J/kg/K and calculated 259.84 J/kg/K for oxygen.

Run `python benchmark.py` with CoolProp 8.1.0, NumPy and SciPy. Geometry SHA-256 `95f6ebf1e9384297fc30074fcfeccc2f97d1d09fe5997f877bc286200e30d22e`. The present power calculation has no clearance dependence.
