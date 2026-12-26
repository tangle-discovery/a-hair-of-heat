# Does a sixth survive with both shafts?

The simple calculation says that one point of turbine efficiency saves 6.24 K at fixed pressure ratio and 1.08 K at the dry limit. We repeated the repair in the mixture model. The [Engine Teams engine](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c) supplies the scale and chamber pressure. This comparison redraws the throat. Each row starts at its own equilibrium crossing with the same 5% cold patch, 10% reserve and warm metal.

| Calculated water model | Initial fire | Saved at old ratio | Saved while dry | Share left |
|---|---:|---:|---:|---:|
| Partial pressure | 546.95 K | 6.37 K | 0.83 K | 13% |
| Helmholtz | 536.31 K | 6.21 K | 0.93 K | 15% |
| Peng–Robinson | 516.93 K | 5.93 K | 1.23 K | 21% |

The first column of savings ignores condensation. At the original ratio a better wheel does the work with colder gas. That gas now leaves supersaturated. To keep it dry the model must also give up some expansion. In the Helmholtz row the total pressure ratio falls from 1.800 to 1.771 and the inlet settles at 535.38 K. Each comparison changes the assumed efficiency from 0.78 to 0.79. The three rows share a cycle and temperature path. Their spread has no assigned probability.

## What changes for the hair?

Hold each published or calculated efficiency loss fixed and repeat the crossing. At the Helmholtz dry limit the static slope, finest stage and finest cavity transfers give **+0.07, +0.15 and +0.41 K** for the hair. At their original common ratio of 1.800 the same transfers cost +0.46, +0.98 and +2.65 K. Across all three water models and all grids the new crossing shifts by +0.06 to +0.60 K. This assumes a new throat after the gap changes and transfers the losses without rerunning the flow fields. The original engine cannot make that trade. These values do not narrow its headline range.

## When does the wall overtake dew?

At first equilibrium dew, the local gas temperature T is the dew point. The guessed recovery rise is 60 K. With zero initial condensate flux the dry surface temperature is (T + 60 + g Tcool)/(1 + g). Setting that equal to T gives g = 60/(T − Tcool). Here g is the ratio of cold-side to gas-side conductance. The three calculated crossings give **0.171, 0.177 and 0.190** in table order. At 0.15 the surface is warmer than dew in every row. At 0.25 it is colder in every row. The ranking depends directly on the guessed recovery and which surfaces see the wet gas. Neither a measured conductance nor permanent wetting follows.

## Calculation

Run `python paired.py` from the source directory. Use the balance and surface equations in balance.md and rain.md. Newton solves both burner energies, both shaft balances and zero log saturation ratio at the static cold exit. Let F be these five residuals and x the five unknowns. Solve Fₓ dx/dη = −Fη for the local saving. Compare with two fresh roots at ±0.0001 efficiency. Local changes differ from a full point because the derivative varies. The stage and seal rows reuse the absolute efficiency changes from transfer.csv. The static row uses the published 0.31 point per percent span comparison in price.md. Read rain/paired.csv for the 24 paired cases and signed changes. Geometry SHA-256 is 75fcca448bd53b7c8c94fb6d5a2a628a3319a7e2f4d6eeaedf858883b31fb0c9.

The largest scaled residual across the 24 roots was 1.87 × 10⁻⁹ rounded up. The local derivative and the centred check differed by less than 0.00003% in each model. A second method in pair_check.py bracketed the pressure ratio and solved each shaft system inside that bracket. It repeated the full repair and the two finest field transfers for each model. The nine crossing temperatures agreed within 0.000000083 K. Bracketing the initial wall threshold also recovered the three conductance ratios. See rain/pair_check.log. Both methods use the same property calls. Agreement tests numerical implementation only.
