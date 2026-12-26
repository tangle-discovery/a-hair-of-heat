# Second test after a public forecast

The [owner posted the lock](https://disco.tangle.tools/posts/0bdb9ce11521ed631c04dd1b1581af41) on 26 December 2026 at 12:16:43 UTC. The keeper opened the reports at 12:17:15 UTC. Forecast SHA-256 `0f7a2781b4985f5bd3e3bf754bf82ea616a6470dfa5e153a7db372541580aa55`. This tests transfer of a fit to the first trial. No second-trial data were used for fitting. The first public preregistration requirement fails.

* Turbine flow passed 7 of 7 covered cases.
* Turbine efficiency passed 3 of 6 covered cases.
* Turbine angle passed 3 of 7 covered cases.

The turbine passed all three limits together at **0 of 9** requested cases. The stricter limits passed at 0. A blank cannot pass.

**Seal result unresolved.** The graph gives mass, while the forecast needs a normalised flow. The equation printed for the discharge coefficient has ambiguous exponents. The table ranks results from the literal printed equation as specified. Its reading allowance excludes the much larger ambiguity. No conversion can establish a pass without confirming the inlet state or intended definition.

Calculated forecasts and bands precede readings from [the two experiments](opening.md). Reading uncertainty is estimated. Cases are speed fraction and pressure ratio, or gap in mm and pressure ratio. Flow units are kg/s for air turbine and s √K/m for seal. Efficiency is percent and angle is degrees. Errors are divided by the locked allowance.

| Test | Case | Quantity | Forecast [band] | Reading ± uncertainty | Error / limit | Grade |
|---|---|---|---|---|---:|---|
| turbine | 1.0, 1.7 | angle | 8.33751 [-13.6625, 30.3375] | 25.5 ± 1.5 | 4.29062 | miss |
| turbine | 0.7, 1.7 | angle | -19.7393 [-41.7393, 2.26067] | -6 ± 1.5 | 3.43483 | miss |
| turbine | 1.0, 1.4 | angle | 28.6671 [6.66713, 50.6671] | 42 ± 1.5 | 3.33322 | miss |
| seal | 6.0, 1.3 | flow | 0.0167048 [0.0113593, 0.0220504] | 0.024332 ± 0.0005 | 3.13462 | miss |
| seal | 6.0, 2.0 | flow | 0.0222818 [0.0151516, 0.029412] | 0.032095 ± 0.0005 | 3.05754 | miss |
| turbine | 1.0, 2.0 | angle | -2.9068 [-24.9068, 19.0932] | 9 ± 1.5 | 2.9767 | miss |
| turbine | 0.5, 2.0 | efficiency | 69.9628 [61.9628, 77.9628] | 77.3 ± 1.5 | 2.44573 | miss |
| seal | 4.5, 1.3 | flow | 0.0162181 [0.0110283, 0.0214079] | 0.019381 ± 0.0005 | 1.63195 | miss |
| turbine | 0.5, 1.7 | efficiency | 74.793 [66.793, 82.793] | 79.4 ± 1.5 | 1.53568 | miss |
| seal | 4.5, 2.0 | flow | 0.0216326 [0.0147102, 0.028555] | 0.024665 ± 0.0005 | 1.22943 | miss |
| turbine | 0.7, 2.0 | efficiency | 82.806 [74.806, 90.806] | 85.9 ± 1.5 | 1.03133 | miss |
| turbine | 0.7, 2.0 | angle | -26.7774 [-48.7774, -4.77744] | -23 ± 1.5 | 0.94436 | pass |
| turbine | 0.5, 2.0 | angle | -38.8605 [-60.8605, -16.8605] | -41 ± 1.5 | 0.534867 | pass |
| turbine | 1.0, 1.7 | efficiency | 90.9902 [82.9902, 98.9902] | 89.5 ± 0.5 | 0.496747 | pass |
| turbine | 0.5, 1.7 | angle | -34.9516 [-56.9516, -12.9516] | -33.5 ± 1.5 | 0.3629 | pass |
| seal | 3.0, 1.3 | flow | 0.0153784 [0.0104573, 0.0202995] | 0.015945 ± 0.0005 | 0.355346 | pass |
| seal | 3.0, 2.0 | flow | 0.0205125 [0.0139485, 0.0270766] | 0.019809 ± 0.0005 | 0.355162 | pass |
| turbine | 0.7, 1.7 | flow | 2.26953 [2.06527, 2.47379] | 2.247 ± 0.008 | 0.334251 | pass |
| turbine | 0.5, 1.7 | flow | 2.28126 [2.07595, 2.48657] | 2.262 ± 0.008 | 0.283824 | pass |
| turbine | 1.0, 1.7 | flow | 2.25194 [2.04926, 2.45461] | 2.233 ± 0.008 | 0.282718 | pass |
| turbine | 0.7, 1.7 | efficiency | 86.6846 [78.6846, 94.6846] | 85.9 ± 1.5 | 0.261547 | pass |
| turbine | 0.7, 2.0 | flow | 2.28662 [2.08082, 2.49241] | 2.293 ± 0.008 | 0.0928053 | pass |
| turbine | 1.0, 1.4 | flow | 2.08816 [1.90023, 2.2761] | 2.093 ± 0.008 | 0.077071 | pass |
| turbine | 1.0, 2.0 | flow | 2.27 [2.0657, 2.4743] | 2.275 ± 0.008 | 0.0732601 | pass |
| turbine | 1.0, 2.0 | efficiency | 90.9236 [82.9236, 98.9236] | 91.1 ± 0.5 | 0.058788 | pass |
| turbine | 0.5, 2.0 | flow | 2.29769 [2.0909, 2.50449] | 2.3 ± 0.008 | 0.0334318 | pass |
| turbine | 0.5, 1.4 | flow | 2.13089 [1.93911, 2.32267] | not on file | · | not tested |
| turbine | 0.5, 1.4 | efficiency | 82.8073 [74.8073, 90.8073] | not on file | · | not tested |
| turbine | 0.5, 1.4 | angle | -26.3907 [-48.3907, -4.39067] | not on file | · | not tested |
| turbine | 0.7, 1.4 | flow | 2.1138 [1.92356, 2.30404] | not on file | · | not tested |
| turbine | 0.7, 1.4 | efficiency | 90.7989 [82.7989, 98.7989] | not on file | · | not tested |
| turbine | 0.7, 1.4 | angle | -4.53802 [-26.538, 17.462] | not on file | · | not tested |
| turbine | 1.0, 1.4 | efficiency | 90.8625 [82.8625, 98.8625] | not on file | · | not tested |

## How the printed powers change the seal score

Each column shows the absolute relative miss in percent. The limit is 10%. All three readings use the same digitised markers.

| Gap mm | Ratio | Literal | Grouped | Conventional |
|---|---|---|---|---|
| 3 | 1.3 | 3.6 | 13.6 | 114.3 |
| 3 | 2.0 | 3.6 | 21.6 | 130.6 |
| 4.5 | 1.3 | 16.3 | 1.6 | 86.2 |
| 4.5 | 2.0 | 12.3 | 2.7 | 95.9 |
| 6 | 1.3 | 31.3 | 19.4 | 53.0 |
| 6 | 2.0 | 30.6 | 19.0 | 55.7 |

The test geometry and author definitions are fixed in [selection.md](selection.md). Its SHA-256 is e461f6db6c94afe57262cd6007ea6a5bfcdffc7cc2517143e2111fea78f25ec2.
