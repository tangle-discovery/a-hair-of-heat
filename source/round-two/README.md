# The next four comparisons

**Prepared, large grids unrun.** Round one found almost the same extra leakage on three grids. The last price still changed by 195% of the finest value. Even a longer coarse run drifted. First check whether the difference of losses settles at a common iteration count and pressure, then compare grid sizes. Increasing the cell count cannot cure the wrong trial power or an unvalidated friction law.

## Stage and blade surface

Each folder contains two smooth inputs for 240 and 320 µm clearance and two more with the same 1 µm model roughness on both faces of each rotor blade. The gaps are radial at 126 mm. The numerical row uses a 122 mm tip and preserves the opening area. The shroud coefficient is unchanged. Input hashes and exact counts are in cases.json. The geometry is the calculated stage in stage/stage.py, separate from the display profile. Two rows give 2 × pitch intervals × radial intervals × axial intervals per row. All timing entries below are calculated **core hours per pair**, excluding startup and postprocessing.

| Directory | Cells | 4,000 steps | More steps as spacing shrinks | What the pair tests |
|---|---:|---:|---:|---|
| 1m | 1,000,008 | 0.41 | 0.56 | Does the 0.87 to 3.29 K numerical spread persist? |
| 2m4 | 2,400,300 | 0.98 | 1.79 | Is the change monotone with grid spacing? |
| 5m6 | 5,599,800 | 2.30 | 5.54 | Compare three successive differences at matched loss drift |
| 12m5 | 12,500,100 | 5.13 | 16.16 | Check the 15% target using the last three resolved grids |

The two [timed reference runs](../stage/data/fine.md) took 293.067 and 296.481 CPU seconds at 399,168 cells and 4,000 steps. Scale their sum by cell ratio for the first estimate and by cell ratio to the power 4/3 for the second. Both extrapolations are guesses. Running the rough pair as well doubles each estimate. These cases do not all fit a 40 core hour budget under the slower assumption. Compare rough and smooth at each fixed clearance to challenge the 0 to 3 point roughness allowance. Wall distance, equivalent sand roughness and Reynolds number transfer still need independent checks.

Run `python round-two/decks.py` from the source root to regenerate only the inputs. From a private round-one stage working directory with cbase, the property table and the two downloaded files, run `python /path/to/round-two/prepare.py 1m` to check hashes and dimension substitutions. Repeat for each key. In round two only, adding `--prepare` builds a local executable with enlarged index limits and interpolates a common restart into four directories. Existing directories are protected. The solver is [John Denton's MULTALL 20.9](https://sites.google.com/view/multall-turbomachinery-design) and stays outside the repository. Compilation at enlarged dimensions, memory use and the large cases are **not tested**. Each case uses the same new-format input, intype and restart conventions as stage.py. The solver expects a terminal. Keep both paired histories, solver CPU times and conservative exit fields. Compare the change in energy defect with the change in work and reject a sign smaller than that defect.

A 200-step coarse pilot caught a real parser error. The solver read the shroud gap as a roughness. Moving the surface records before the shroud records fixed it. The corrected [pilot](pilot.log) read zero for the stationary row and 0, 0, 1, 1 µm for the rotor. Both exited normally. The pilot tests input interpretation only. Run pilot.py inside the round-one stage working directory to repeat.

## Fog

Run `python round-two/wet.py --check` to reproduce two archived 65-station trajectories and test their liquid peaks against rain/kinetic_grid.csv. The calculated mean path remains effectively dry. In the 5% colder path the water fraction reaches 0.806% by mass at nominal surface tension. Changing tension by ±10% moves first onset from 28.39 to 32.36 MPa. That interval is a sensitivity check. It gives no coverage guarantee in dense oxygen.

For a new dry streamline, use the cold.csv columns and a matching JSON record with the new path hash, geometry hash and mole fractions in the stated order. Run `python round-two/wet.py round-two/cold.json round-two/mean.json` for the supplied inputs. Each trajectory carries four moments forward at two time resolutions and three guessed surface tensions. This is one-way transport including local heat release. It has no feedback to the three-dimensional flow or direct liquid impingement model. The wet examples use the pressure-cap cycle, distinct from the reference stage decks. They are not extracts of a large run.

The timed check took 4.85 CPU seconds with imports. A single 2,560-step cold integration took 0.045 CPU seconds at nominal tension. Scaling that integration alone to 1,000 paths and three tensions gives about 135 CPU seconds, plus property and streamline work. Timing is in wet.log. Sample trailing wakes and cold patches separately with mass weights to challenge the 0 to 6.3 K wet loss and the delayed onset band. These calculations do not settle the metal temperature or ice limit.

## Before comparing two gaps

From the source root run `python round-two/audit.py` for the archived six final rows. Supply a CSV path to test other paired reports at equal steps. In each pair place the smaller gap first. Supply case, step, kW, m1, m2, h1 and h2 with inlet and outlet flow in kg/s and total enthalpies in kJ/kg. The audit checks both members against the 0.01% mass and flux limits. Look also at the paired change with a shifted enthalpy datum. Changing both enthalpies by a constant changes the flux residual by that constant times the mass error. An apparent pass under a convenient zero cannot excuse a mass error.

The exact identity Δ(mw) = mean(w) Δm + mean(m) Δw separates the flow term from the specific work term. The 363 kg/s column is a comparison at a common multiplier only. The model must still be solved at matched duty and geometry. Reject the three archived pairs for narrowing the headline.
