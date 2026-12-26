# Printouts of the stage flow program

These are the complete printouts of MULTALL 20.9 for the runs described in [source/stage/progress.md](../source/stage/progress.md), as saved during the work. The shorter extracts that the notes quote are in `source/stage/data/`.

| File | What it is |
|---|---|
| `raw-seeds.md` | the two starting runs, 99,792 cells. `c24` starts from a guessed flow and went unstable at the outlet, so it was stopped at step 3,290. `cbase` carries on from there with calmer settings for 3,200 steps; the pairs below start from it. Inputs and histories: [seeds.md](../source/stage/data/seeds.md) |
| `raw-coarse.md` | the 0.24 and 0.32 mm pair, 99,792 cells |
| `raw-medium.md` | the same pair, 199,980 cells |
| `raw-fine.md` | the same pair, 399,168 cells |
| `raw-pilots.md` | six small trial runs, the failed ones included |
| `raw-nozzles.md` | two nozzles with known answers |
| `lut.md` | the table of gas properties the runs read, made with CoolProp 8.1.0 |

Case names end in the gap: `24` is 0.24 mm, `32` is 0.32 mm.
