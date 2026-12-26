# Time and limits

Recorded on 26 December 2026 UTC. The run began at 11:58:17. Checkpoint pictures were saved with the project. A machine-wide cumulative CPU meter is not on file.

| Calculation | Recorded CPU seconds | Coverage |
|---|---:|---|
| Stage | 1,264.94 | Saved solver cases, verification and short reruns |
| Seal | 4,220.51 | 11 geometry cases and 8 boundary cases including their restarts |
| Seal worker total | 5,795.09 | Includes the row above, development and compilation |
| Structure worker total | 706.45 | Includes the independent repeat on both sections |
| Coupled cycle | 13.76 and 14.91 | Original and independent invocation |
| Reference rebuild | 135.64 elapsed | Sequential subprocesses in the fresh replay |

The three processors allowed for solving over the first two hours bound even continuous solving at six core hours in that period. The solver records are partial timings and overlap. They are not an invoice. Further coarse stage repeats were interrupted, with the last common complete record retained at step 4,000. The new roughness parser check cost 12.58 CPU seconds for its final two short runs. The larger cases in round-two were not run. The stage and cavity solvers used one processor per process.

The hash of the second forecast was published before its measurements were opened.

The additional paired dew calculation recorded 6.23 CPU seconds. The scalar bracketing check recorded 5.05 CPU seconds. These are separate new calculations after the first two hours.
