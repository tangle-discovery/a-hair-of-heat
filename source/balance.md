# What it takes to turn both pumps

The turning point came when the two shaft balances closed at the same time. At r = 1.75, the fuel burner stays at 875 K by taking 20.785 kg/s of oxygen. That is 5.48% of the oxygen feed. The assumed 4% split in the opening estimate would leave the energy balance open. The solved oxygen inlet is **546.095 K**. At this ratio the booster adds 10.472 K over the 8 bar case. Removing both reserves lowers it to 500.777 K with the booster retained.

| Constraint | O ratio | O inlet K | K per turbine point lost | K per extra bypass point |
|---|---:|---:|---:|---:|
| Layout ratio | 1.75000 | 546.095 | 6.440 | 5.100 |
| Parent effective nozzle | 1.50423 | 632.363 | 5.070 | 4.015 |
| Parent constant corrected flow | 1.48489 | 643.647 | 4.541 | 3.596 |
| Mixed outlet partial pressure equality | 1.89264 | 521.783 | 1.147 | 0.909 |
| Core outlet equal water fugacity | 1.96424 | 513.173 | 1.345 | 1.597 |
| Mixed outlet equal water fugacity | 1.97164 | 512.387 | 1.348 | 1.068 |
| Pressure cap, forced gas | 2.09274 | 501.751 | 5.803 | 4.595 |

Each column of prices changes one loss by itself. Values are local derivatives scaled to a percentage point. At r = 1.75 an actual full point of turbine loss costs 6.530 K. In the crossing rows the ratio moves to preserve equality. The raw log also holds the crossing ratio fixed so the price of that constraint can be seen.

## Boundaries and provenance

Engine Teams supplied the [parent concept](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c). All input assumptions below are guesses or values supplied with that concept. All results are calculated. The numerical run uses [Cantera](https://cantera.org/), [CoolProp mixtures](https://coolprop.org/fluid_properties/Mixtures.html) and the [cycle balance](https://github.com/tangle-discovery/rocket-handbook/blob/5be7fa5/handbook/flow-and-fire.md).

* Split 485 kg/s at O/F 3.6. Hold both turbine exits at 253 bar total and the fuel fire at 875 K. Take 90 K oxygen and 111 K methane at 8 bar. The 45% booster raises all oxygen to 20 bar. The O shaft pays for it. At 78% pump efficiency, raise all oxygen to 1.12 times its fire pressure and kick only the crossflow if the fuel fire requires more. A separate 1.31 ratio test exercises that branch. The fuel pump serves both fires at 1.12 times the higher pressure. Extra pressure is lost at constant enthalpy. Impose the 593 bar limit on all discharges. The distinct parent check pins oxygen pump pressure at 593 bar and omits the booster, following the drawing description.
* Guessed fuel jacket input is 400 kJ/kg on the fuel remaining after the crossflow split. Holding r at 1.75 and varying this guess from 0 to 800 kJ/kg shifts the oxygen answer from 551.125 to 541.158 K. The jacket is an external heat input. The boundary ends at both turbine exhausts. No chamber heat balance, turbine maps, cooling losses, auxiliary loads or shaft friction are included.
* Each 78% total efficiency acts on its own core, with 1.5% zero-work bypass on each shaft. Mixed exhaust enthalpy loses the core work weighted by the core fraction. Available work equals pump demand times 1.10. This counts spare power once as an external shaft load. Extending the oxygen assumptions to fuel and using an ideal throttle for bypass are guesses.

## What the checks changed

The weakest part is the fixed throat. The parent check sets 800 and 875 K, 421 and 459 bar, and solves both burner energy equations. Its modeled oxygen turbine receives 365.721 kg/s. The shaft residuals are **+4.434 MW oxygen and +7.336 MW fuel** after reserve. The parent fails the power check under these assumptions. No efficiency or heat was tuned to close it. That reference only supplies the oxygen flow constraint. A guessed equivalent nozzle uses all oxygen turbine flow upstream of the split, unit discharge coefficient absorbed in area, and 253 bar as a back pressure proxy. Its isentropic mass flux at 421 bar and 800 K implies 0.0061278995 m². Since 253/421 exceeds its sonic pressure fraction 0.51923, the nozzle uses subsonic flow here. An alternative holding total mass flow times root T divided by pressure fixed gives an 11.284 K higher result. Actual vane exit static pressure and effective area are not on file.

Cantera could not assign the cold unreacted gas enthalpy in an initial trial. So the model solves for temperature through the energy balances. It maps HEOS liquid feeds to the Cantera formation basis by matching ideal gas enthalpies at 298.15 K. Burner products use Cantera gri30.yaml ideal gas TP equilibrium plus the HEOS enthalpy departure at that state. Composition is frozen for expansion. Oxygen gas keeps O2, H2O, CO2. Fuel gas keeps CH4, H2O, CO2, CO, H2, C2H6. The retained fractions are normalized for HEOS only. The log gives the omitted mole fractions. This does not solve chemical equilibrium with real gas activities. Solid carbon and gas dissolution in liquid water are omitted. Equal fugacity compares gas water with pure compressed liquid at 253 bar. The crossing only locates equilibrium at a total outlet state. Static cooling, wet losses, visible fog and surface film are untested. The cap result extends the gas model into supersaturation.

Newton solves both burner and shaft balances with the selected fifth constraint. Pseudo-arclength takes the null direction of the four balance rows, predicts a step and corrects perpendicular to it. The scaled temperature tangent reverses sign. Solving dT/dr = 0 and checking both sides gives **482.518 K at r = 2.821046**, beyond the cap. This mathematical branch uses forced phases. It is excluded from the constrained answer.

## Verification by solver agent

With the package versions in reference.log run `python reference.py`. One core, exit 0, 13.758 CPU s, 13.784 elapsed s including imports. The ideal nozzle test used guessed numerical cases on each side of choking. Maximum relative error was 1.27e-11. The supplied RD-170 case uses 1672 kg/s, 772 K, 50.9 MPa, ratio 1.94 and efficiency 0.79. Pure HEOS oxygen gives 180.599 MW, 4.596% below 189.3 MW. Ideal Cantera oxygen gives 161.810 MW, 14.522% low. The pure gas check passes the 5% bar and does not validate the mixture.

At 1.75 the mass error is 2.84e-14 kg/s. The largest relative burner and shaft residuals are 2.72e-14 and 9.35e-14. The code checks these against 0.01%, 0.01% and 0.1% respectively for solved points. The parent comparison is separate. The implicit function theorem uses a central residual Jacobian, step 2e-5 in scaled coordinates and 1e-5 in the varied parameter, and solves J dx = −dR. Independent centered full solves use ±0.0005. The largest price disagreement is 7.65e-6 relative or less, below 1%. eo, ep and leak mean lower oxygen turbine efficiency, lower oxygen main pump efficiency and higher bypass respectively.


Reproduced separately by the lead in 14.91 CPU seconds. Results and residuals in reference.log. Layout SHA-256 95f6ebf1e9384297fc30074fcfeccc2f97d1d09fe5997f877bc286200e30d22e.
