# How far the forecasts missed

The largest miss came from twisted flow at [0.4, 1.4]. Its error was 6.29 times the allowance. The score uses the centre of the published trace and keeps its reading uncertainty visible. No credit for an uncertainty interval merely touching a gate.

The local forecast lock was 2026-12-26 12:04:20 UTC. The keeper opened the target plots at 12:04:47 UTC after confirming SHA-256 `4291e42f72039e28c07b83782a81550f4ae94b3efbedd50075f13d75841b662a`. No public timestamp is on file.

* **Seal** passed 3 of 6 requested cases. 6 have coverage.
* **Water** passed 2 of 2 requested cases. 2 have coverage.
* **Untwisted** passed 0 of 9 requested cases. 5 have coverage. The stricter test passed 0.
* **Twisted** passed 0 of 9 requested cases. 5 have coverage. The stricter test passed 0.

The map needs all three quantities inside their limits at the same point. Only five of nine points have readable curves per rotor. The primary test needs seven. Twisted is supplementary. The seal needs every case within 10%. Water needs both within 20%. The application near 450 K extends 73 K below the nearest isotherm.

Case pairs give gap in mm and pressure ratio, temperature in K and pressure in MPa, or speed fraction and total pressure ratio. Seals use s √K/m. Map units are percentage points, kg/s and degrees. Water is mole fraction. Bands are calculated model spreads or guesses. The keeper read experimental curves and calculated efficiency from measured traces. Reading allowances are guesses. See [the sources](opening.md) and [scoring protocol](protocol.md).

| Rig | Case | Quantity | Forecast [band] | Read ± uncertainty | Error / limit | Grade |
|---|---|---|---|---|---:|---|
| twisted | 0.4, 1.4 | flow | 0.93861 [0.86352, 1.0137] | 1.157 ± 0.007 | 6.2919 | miss |
| untwisted | 0.4, 1.4 | flow | 0.93861 [0.86352, 1.0137] | 1.149 ± 0.007 | 6.1036 | miss |
| twisted | 1.1, 1.4 | efficiency | 70.992 [61.992, 79.992] | 88 ± 3.6 | 5.6694 | miss |
| untwisted | 1.1, 1.4 | efficiency | 70.266 [61.266, 79.266] | 86.9 ± 3.6 | 5.5448 | miss |
| untwisted | 0.7, 1.4 | flow | 0.9679 [0.89046, 1.0453] | 1.09 ± 0.007 | 3.7341 | miss |
| twisted | 0.7, 1.4 | flow | 0.9679 [0.89046, 1.0453] | 1.09 ± 0.007 | 3.7341 | miss |
| twisted | 1.1, 2.2 | angle | -32.891 [-44.891, -20.891] | -20.6 ± 1.5 | 3.0728 | miss |
| untwisted | 1.1, 2.2 | flow | 1.3011 [1.197, 1.4052] | 1.202 ± 0.007 | 2.7476 | miss |
| twisted | 1.1, 2.2 | flow | 1.3011 [1.197, 1.4052] | 1.203 ± 0.007 | 2.7176 | miss |
| untwisted | 1.1, 2.2 | angle | -33.112 [-45.112, -21.112] | -22.8 ± 1.5 | 2.578 | miss |
| seal | 0.13, 2 | flow | 0.022247 [0.017798, 0.026697] | 0.0276 ± 0.0006 | 1.9394 | miss |
| seal | 0.13, 1.3 | flow | 0.017224 [0.013779, 0.020669] | 0.0204 ± 0.0006 | 1.5569 | miss |
| untwisted | 0.7, 2.2 | angle | -45.669 [-57.669, -33.669] | -39.7 ± 1.5 | 1.4923 | miss |
| twisted | 0.7, 2.2 | angle | -45.657 [-57.657, -33.657] | -39.8 ± 1.5 | 1.4642 | miss |
| untwisted | 1.1, 1.4 | flow | 1.0289 [0.94659, 1.1112] | 1.064 ± 0.007 | 1.0995 | miss |
| twisted | 1.1, 1.4 | flow | 1.0289 [0.94659, 1.1112] | 1.064 ± 0.007 | 1.0995 | miss |
| seal | 0.25, 2 | flow | 0.024658 [0.019726, 0.02959] | 0.0276 ± 0.0006 | 1.0659 | miss |
| twisted | 0.4, 1.4 | efficiency | 68.02 [59.02, 77.02] | 71.2 ± 1.6 | 1.0601 | miss |
| untwisted | 0.7, 2.2 | flow | 1.2534 [1.1531, 1.3537] | 1.216 ± 0.007 | 1.0249 | miss |
| twisted | 0.7, 2.2 | flow | 1.2534 [1.1531, 1.3537] | 1.22 ± 0.007 | 0.91224 | pass |
| untwisted | 0.7, 2.2 | efficiency | 74.361 [65.361, 83.361] | 76.7 ± 1.4 | 0.77962 | pass |
| untwisted | 1.1, 1.4 | angle | 24.02 [12.02, 36.02] | 27.1 ± 1.5 | 0.76988 | pass |
| untwisted | 0.4, 1.4 | efficiency | 67.324 [58.324, 76.324] | 69.5 ± 1.6 | 0.72536 | pass |
| twisted | 0.7, 2.2 | efficiency | 75.129 [66.129, 84.129] | 77.3 ± 1.4 | 0.7235 | pass |
| twisted | 1.1, 1.4 | angle | 24.089 [12.089, 36.089] | 26.9 ± 1.5 | 0.70269 | pass |
| seal | 0.25, 1.3 | flow | 0.01909 [0.015272, 0.022909] | 0.0205 ± 0.0006 | 0.68757 | pass |
| twisted | 0.4, 1.4 | angle | -38.753 [-50.753, -26.753] | -41.3 ± 1.5 | 0.63686 | pass |
| untwisted | 0.4, 1.4 | angle | -38.774 [-50.774, -26.774] | -40.7 ± 1.5 | 0.4816 | pass |
| untwisted | 0.7, 1.4 | efficiency | 86.487 [77.487, 95.487] | 85.1 ± 2.5 | 0.46243 | pass |
| water | 573, 25 | y | 0.43875 [0.34279, 0.50809] | 0.482 ± 0.01 | 0.44861 | pass |
| untwisted | 1.1, 2.2 | efficiency | 87.024 [78.024, 96.024] | 88.3 ± 1.9 | 0.42533 | pass |
| twisted | 0.7, 1.4 | efficiency | 87.381 [78.381, 96.381] | 88.6 ± 2.6 | 0.40634 | pass |
| water | 523, 25 | y | 0.19221 [0.15864, 0.25753] | 0.204 ± 0.01 | 0.28893 | pass |
| seal | 0.51, 2 | flow | 0.026945 [0.021556, 0.032334] | 0.0276 ± 0.0006 | 0.2372 | pass |
| twisted | 1.1, 2.2 | efficiency | 87.923 [78.923, 96.923] | 88.6 ± 1.9 | 0.22559 | pass |
| untwisted | 0.7, 1.4 | angle | -10.535 [-22.535, 1.4653] | -10 ± 1.5 | 0.13368 | pass |
| twisted | 0.7, 1.4 | angle | -10.461 [-22.461, 1.5391] | -10 ± 1.5 | 0.11523 | pass |
| seal | 0.51, 1.3 | flow | 0.020861 [0.016689, 0.025034] | 0.0209 ± 0.0006 | 0.018531 | pass |
| untwisted | 0.4, 2.2 | efficiency | 50.627 [41.627, 59.627] | not on file | · | not tested |
| untwisted | 0.4, 2.2 | flow | 1.2309 [1.1324, 1.3294] | not on file | · | not tested |
| untwisted | 0.4, 2.2 | angle | -51.614 [-63.614, -39.614] | not on file | · | not tested |
| untwisted | 0.4, 2.8 | efficiency | 46.104 [37.104, 55.104] | not on file | · | not tested |
| untwisted | 0.4, 2.8 | flow | 1.2371 [1.1381, 1.3361] | not on file | · | not tested |
| untwisted | 0.4, 2.8 | angle | -51.552 [-63.552, -39.552] | not on file | · | not tested |
| untwisted | 0.7, 2.8 | efficiency | 69.415 [60.415, 78.415] | not on file | · | not tested |
| untwisted | 0.7, 2.8 | flow | 1.2595 [1.1587, 1.3602] | not on file | · | not tested |
| untwisted | 0.7, 2.8 | angle | -45.443 [-57.443, -33.443] | not on file | · | not tested |
| untwisted | 1.1, 2.8 | efficiency | 85.473 [76.473, 94.473] | not on file | · | not tested |
| untwisted | 1.1, 2.8 | flow | 1.3069 [1.2024, 1.4115] | not on file | · | not tested |
| untwisted | 1.1, 2.8 | angle | -36.42 [-48.42, -24.42] | not on file | · | not tested |
| twisted | 0.4, 2.2 | efficiency | 51.15 [42.15, 60.15] | not on file | · | not tested |
| twisted | 0.4, 2.2 | flow | 1.2309 [1.1324, 1.3294] | not on file | · | not tested |
| twisted | 0.4, 2.2 | angle | -51.609 [-63.609, -39.609] | not on file | · | not tested |
| twisted | 0.4, 2.8 | efficiency | 46.581 [37.581, 55.581] | not on file | · | not tested |
| twisted | 0.4, 2.8 | flow | 1.2371 [1.1381, 1.3361] | not on file | · | not tested |
| twisted | 0.4, 2.8 | angle | -51.547 [-63.547, -39.547] | not on file | · | not tested |
| twisted | 0.7, 2.8 | efficiency | 70.133 [61.133, 79.133] | not on file | · | not tested |
| twisted | 0.7, 2.8 | flow | 1.2595 [1.1587, 1.3602] | not on file | · | not tested |
| twisted | 0.7, 2.8 | angle | -45.428 [-57.428, -33.428] | not on file | · | not tested |
| twisted | 1.1, 2.8 | efficiency | 86.357 [77.357, 95.357] | not on file | · | not tested |
| twisted | 1.1, 2.8 | flow | 1.3069 [1.2024, 1.4115] | not on file | · | not tested |
| twisted | 1.1, 2.8 | angle | -36.384 [-48.384, -24.384] | not on file | · | not tested |

Shared geometry SHA-256 95f6ebf1e9384297fc30074fcfeccc2f97d1d09fe5997f877bc286200e30d22e. Separate test geometries are fixed by [conditions](conditions.md) in the commitment.
