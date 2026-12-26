# Repeating the heat calculation

The source root contains layout.json, stage.json and ports.json. Times, powers, pressures and lengths in the port file are SI. The plotted clearance is in millimetres. The thermal balance uses bar at its boundary. This is a numerical comparison derived from the [Engine Teams engine](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c).

The reference calculation used Linux, Python 3.12 and Node.js. From the source root in a fresh Python environment, the following command installs the pinned numerical dependencies and runs the calculation in a separate directory.

```sh
python -m pip install -r requirements.txt && python repeat.py
```

The fresh calculation recomputes both shaft balances, independent pure-oxygen benchmark, fold, response polynomials, 78 fault pairs, static paths, dew surfaces, moment transport, wet losses, plots and 10,000 paired price draws. It re-scores the locked forecasts without altering them and checks the archived finite element results. Read ../repeat-run/headlines.json and the individual logs. No large flow solver or new stress solution is invoked by this command. Their records and reproduction paths are separate. The headline is deliberately based on three screening models because the stage calculation failed its convergence test.

* For an interrupted calculation, add `--resume`. The source fingerprint must still match. Files with a completed step marker are retained. For a separate new calculation, specify `--dest ../another-run`.
* For a fast check with the archived fluid tables, use `python repeat.py --tables --dest ../table-check`. This regenerates the prices and the isolated corner calculation. Compare with headlines.json. In particular, the two rounded widths use all methods and all draws at 0.32 mm relative to 0.24 mm. The two equilibrium temperature ranges use the 5% cold patch. The 6.24 K and 1.08 K figures use the isolated corner and a full point of efficiency.
* To rebuild the exhibit from the new calculation, run `python ../repeat-run/source/exhibit.py`. It uses the verified Engine Teams page in ../repeat-run/refs/parent.html if available or retrieves and hash-checks it. The resulting page in ../repeat-run/build/index.html runs offline.
* To rebuild the solids and study a different tooth count, install cadquery-ocp-novtk 8.0.1.1.0 and its platform runtime libraries. Run `python remix.py 4 ../four` in the source root. This regenerates the page, prices and STEP model. The earlier field and material comparisons remain reference results. See solids.md.
* The stage and seal flow comparisons have their own checks and require additional local tools. See stage/progress.md, seal/progress.md and round-two/README.md. The metal solver in metal/run.py takes no inputs from the network. Use an empty working directory for each solver. Its archived tables live in metal/data.

The trial inlet, pressure drop, wall coupling, material temperature and fault sizes are assumptions. No tested minimum or proven clearance band is on file.

## Local verification

A fresh calculation in a separate source copy with the installed dependencies reproduced every numerical entry of headlines.json exactly. Its 10,000-row engines.csv matched the original SHA-256 `6b44b61eb9e644e90e8b84ad9a4c63c919e0a9e0fedb63100528b95c3a17db48`. The timed subprocesses took 135.64 seconds of elapsed time summed in sequence. The shell was terminated after results were written. The resume check then exited successfully. Installing from scratch on a second computer is **not tested**.

Run `node transfer.js` to rematch the independent flow losses tabulated in the solver reports. Run `python alloys.py` to regenerate the material register from the layout and the STEP check.

Use `python verify.py` before editing any files to compare the archived evidence against records.json, check the two local forecast commitments, match the port and geometry references and verify every next-round input digest. The public chronology remains a separate test. A fresh export of the tracked source on the same computer also reproduced headlines.json and engines.csv byte for byte using `--tables`. The stage report archives the residual histories. The seal report includes final residuals and interval drift. Complete solver console logs are absent.

The full command also runs paired.py. Its equilibrium repair comparison starts from the previously computed minimum.csv. Run `python pair_check.py` for the separate scalar bracketing test. The new 24 cases and nine checks were run separately. The updated headline collector was tested with the archived tables.
