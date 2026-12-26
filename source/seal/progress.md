# The three-fin cavity

Guessed geometry. This study has a separate numerical geometry. Its input generator SHA-256 is 3618ed6933c40d26239bc84a28c089c9bb1f773078066336d2705f6182ea7a93.


**E(1) gives 2.69 K for 80 micrometres, with 2.02 to 3.46 K across the tested inlet assumptions.** The biggest unknown here is how much pressure reaches the seal. These are model scenarios on the layout wheel, with no measured geometry or statistical confidence level. The loss includes leakage, wall drag and mixing once.

## A hair at the reference gap

The strongest resolved comparison here is **2.692 K** for an opening from 0.24 to 0.32 mm on the fine mesh, with the layout cycle response held fixed. The extra flow is **2.344331 kg/s** or 0.646 % of stage flow. The calculated loss rises by **0.418040 efficiency points**. This price replaces the 2.909 K pilot estimate. That pilot compared dissimilar iteration histories. The two runs now have the same grid, stopping test and iteration count.

|Fine mesh result|0.24 mm|0.32 mm|
|---|---:|---:|
|Leak, kg/s|5.741324|8.085655|
|Mass-weighted outlet total pressure, bar|249.8886|250.2471|
|Fully mixed total pressure, bar|249.5881|249.8631|
|Equivalent total pressure loss, bar|6.6390|8.3669|
|Entropy produced through shroud end, W/K|551.55|678.32|
|Downstream including remaining mixing, W/K|361.11|487.70|
|Total, W/K|912.67|1166.02|
|Work-equivalent loss, points|1.505915|1.923955|

Raw outlet total pressure rises even as the loss grows. More high-pressure gas entered the mixing strip. The added entropy of 253.35 W/K divides almost equally between the seal and re-entry. At the shroud end 3.04 and 3.28 kg/s recirculate back into the cavity while the jet goes forward. Summing just the positive flow would overstate leakage. The cut through the three fins agrees on net mass flow within 0.000002 kg/s for each fine case.

|Cells|Steps compared|Extra kg/s|Extra points|K at 6.440 K per point|
|---:|---:|---:|---:|---:|
|2525|8400|2.358834|0.423120|2.724891|
|5798|10000|2.379285|0.424770|2.735516|
|13191|12000|2.344331|0.418040|2.692179|

The last refinement shifts the price by 0.04334 K or **1.61 % of the fine value**. The finest matched pair shifted 0.00073 K since step 10500. A comparison of 7000 against 8400 steps on the coarse grid had given 2.687237 K. Aligning both at 8400 steps gives a price within the 2.692 to 2.736 K mesh spread. The matched trend reverses direction. I cannot infer an asymptotic order or certify a 15 % bound. As a conservative numerical screen, adding the absolute last changes of all four middle and fine runs to their observed mesh shift gives 0.132 K, about 4.9 %. That screen leaves model uncertainty open.

The largest uncertainties are the local pressure split and the smooth wall law. Even on the fine mesh median housing y+ estimated from k is 713 to 987. Local density falls to 153 kg/m³ and only reaches 221 kg/m³ here. Engine efficiency remains unvalidated. The high swirl, ideal gas, axisymmetric closure and missing upstream losses make this a conditional local model. No blind data were opened.

## What the assumed pressure costs

A larger change comes from where the stage spends its pressure. In separate coarse pairs, vary one inlet assumption while keeping geometry and the other assumptions fixed. The 365 and 415 bar alternatives are guessed ±25 bar about 390 bar. With 240 m/s swirl this spans roughly 30 to 52 % of the stage pressure difference as a local static driving head. These are scenarios. Confidence levels and the true local pressure are not on file.

|Nominal inlet total bar|Swirl m/s|Added kg/s|Added points|K at 6.440 K per point|
|---:|---:|---:|---:|---:|
|365|240|2.018695|0.313542|2.019209|
|390|240|2.358834|0.423120|2.724891|
|415|240|2.659674|0.537688|3.462709|
|390|210|2.568644|0.462888|2.980999|
|390|270|2.099284|0.377708|2.432438|

The last two runs change inlet swirl by a guessed ±30 m/s. At fixed inlet total pressure, more swirl leaves less static pressure to drive the leak. The strip exit assumptions are fixed. The pressure and swirl tests are separate, each on 2525 cells. Combined extremes, wet gas, off-design pressure ratios and a coupled change in the entire stage are not tested.

## Five gaps on the middle grid

At 10000 steps in each case, only the cells at r above 126 mm change between sharp gaps. For the smallest gap a reverse component of 0.02925 kg/s remains at the inlet. The signed flow is tabulated. The last 1000 steps move the first price by 0.0151 K, more than any other opening.

|Running gap mm|Leak kg/s|Loss bar|Entropy W/K|Loss points|K for the next 0.08 mm|
|---:|---:|---:|---:|---:|---:|
|0.08|1.578082|3.193|428.03|0.70626|2.5474|
|0.16|3.545772|4.922|667.76|1.10181|2.6783|
|0.24|5.752355|6.690|919.81|1.51770|2.7355|
|0.32|8.131640|8.445|1177.24|1.94247|2.7387|
|0.40|10.621449|10.149|1434.97|2.36773|Outside sweep|

Rounding both crest edges on all three fins to 0.05 mm radius at 0.24 mm gap raises leakage to 6.706203 kg/s, up 0.953849 kg/s. The equivalent loss increases 0.165891 points, worth 1.06834 K in this comparison. Four straight chords per quarter circle preserve the tip radius and minimum running gap. The estimate is a shape sensitivity only. At 0.32 mm the rounded result is 9.104928 kg/s and 2.103353 points. The price of a hair on these two worn cases is 2.703264 K, compared with 2.735516 K on sharp edges using the same middle grid. Wear adds about a kelvin to each absolute case but scarcely changes the increment. The shape effect has no separate refinement study.

## Independent checks and time

Serial OpenFOAM 1912 patch 200626 from the [Debian package archive](https://deb.debian.org/debian/pool/main/o/openfoam/). run.py includes the archive hashes. Reading applications/solvers/compressible/rhoSimpleFoam/EEqn.H changed the calculation. The stock energy equation lacks a stress work flux. That leaves moving wall work out of the heat account. The script builds OpenFOAM's solver locally and adds the divergence of stress work, following the negative stress convention in linearViscousStress.C. There is no system install.

The pressure ratio 1.10 nozzle and the channel were run before the seal. An early 120 mm nozzle at ratio 1.25 diverged. I used a 40 mm cosine contraction from 2 to 1 mm with 1 mm depth and 160 by 8 cells. Later, with lower density and pressure relaxation on this shorter mesh, I checked three faster flows too. I repeated all four and the channel with a clean local build. The nozzle uses slip walls, viscosity 1e−6 Pa s, 300 K total, 100000 Pa static exit and gamma 1.4. Sizes, gas and conditions are guessed verification cases. Exact values use one-dimensional isentropic expansion from the imposed total state, then exit density × velocity × exit area. All runs use 1800 iterations.

|Ratio|Exact exit Mach|Exact kg/s|Computed kg/s|Error %|Final step initial p residual|CPU s|
|---:|---:|---:|---:|---:|---:|---:|
|1.10|0.372|0.000151865016|0.000151672170|−0.1270|1.06e−10|3.128|
|1.25|0.574|0.000238839912|0.000238462740|−0.1579|8.95e−11|2.662|
|1.45|0.748|0.000318206392|0.000317596421|−0.1917|1.10e−10|2.872|
|1.55|0.817|0.000350592109|0.000349909501|−0.1947|7.40e−11|2.777|

SST smooth 10 mm channel, 240 by 24 cells, 45 m/s inlet, 1 bar exit, 300 K and 1.8e-5 Pa s, guessed. Fitted gradient −1178.203 Pa/m from x 400 to 572.5 mm. Mean speed 45.2707 m/s, estimated density 1.16298 kg/m³, full height Re 29249.35. Darcy f 0.01977308 vs Dean smooth channel reference 4 × 0.073 Re^(−1/4) = 0.02232820, −11.44 %, 1100 iterations, 7.964 CPU seconds. This friction discrepancy is the weakest check. The 15 % stop in code is a guessed screen. It gives no accuracy guarantee on a rotating seal.

The 11 geometry cases used 3586.09 solver CPU seconds. Eight separate boundary runs used another 634.42, from OpenFOAM's final execution times summed across restarts. The whole container had used 5795.09 CPU seconds through the last check, including development, failed trials, build and other processes. All solvers were serial, pinned to one core. Two discarded early startup attempts briefly overlapped on the same core. The reported cases ran one at a time. The largest absolute relative errors among 19 final seal rows were 7.07e−8 mass and 8.79e−8 energy, rounded up. All passed checkMesh with no pressure clipping or turbulence bounding in the final 100 iterations. These are internal checks only. Independent physical validation of this geometry is not on file.


## E(1) calculation

I rejected a uniform static pressure inlet. Net flow through the seal reached 5.769 kg/s at 2800 iterations on the middle grid but 5.94 kg/s flowed back out there. The corresponding energy error was −0.149 %. Allowing pressure to rise outwards to balance swirl removed that large reversal.

* Dimensions from layout.json, matching the E(1) brief. The layout credits Engine Teams' two-fire engine and marks the seal section guessed. x here is layout z. Three square fins at x −6, 0 and 6 mm stand 2 mm above the rotating 124 mm shroud radius. Each crest spans 0.25 mm. Rotation at 27000 rpm gives 356.26 m/s at 126 mm. The stationary wall runs at that radius plus the trial gap. The 0.05 mm worn edge is approximated with straight segments around quarter circles. The exposed shroud end at x 11 mm rotates. An outer 10 mm stream from r 112 to 122 mm enters beside it. Its lower cut is slip. The re-entry path extends another 30 mm, guessed. Numerical wedge half-angle 0.0004 radian. A file comparison found identical face connectivity and exactly equal coordinates at and below 126 mm across the sharp gap changes, covering 4512, 10102 and 22630 vertices on the three grids. Only the cells above this line change, including above re-entry. Solidity, wall motion, dimensional inlet profiles and outlet conditions are held fixed.
* The assignment gives 545 K, 443 and 253 bar total, 363 kg/s, 185 to 270 kg/m³. Those are stage references. The seal sees a fraction of the expansion after the guide row. All local boundary values and gas coefficients below are guesses. Model a dry calorically perfect gas with R = 8314.462618/29.5 J/kg/K, Cp 1130 J/kg/K, viscosity 33 μPa s, Pr 0.72. The effective R puts the density near the given range. There is no independent property fit. No condensation, roughness, blade wakes or eccentricity. This efficiency estimate is unvalidated at this Reynolds number.
* Set a nominal local total pressure of 390 bar to allow 53 bar upstream loss, with 545 K total and 240 m/s inlet swirl. At r 125 mm subtract swirl energy for a static 519.51 K, then isentropically convert to 321.86 bar static, about 41 % of the stage pressure difference above the 243.5 bar static outlet. Use p proportional to r^(Vθ²/RT) for radial equilibrium. Axial speed floats, so reconstructed inlet totals differ slightly. The outlet value allows about 10 bar dynamic head at roughly 100 m/s. Inject the 10 mm stream at 481 K static, 90 m/s axial and 40 m/s circumferential. A stage with 78 % efficiency at 105 mm radius and 80.31 kJ/kg ideal drop would remove about 211 m/s swirl by Euler work. The assumed 200 m/s change approximates that. At the exhaust density and full 88 to 122 mm annulus the stage mean axial speed would be about 90 m/s. Only the outer strip participates here. The prescribed strip velocity does not impose constant total stage flow.
* Smooth adiabatic walls, SST with nutk, kqR, omega and compressible alphat wall functions. Inlet k and omega are 160 and 45000 on the seal and 40 and 16000 on the strip, SI, guessed near 4 to 6 % intensity. Bounded upwind transport is diffusive. SIMPLE startup pressure bounds are 150 to 480 bar. Only final unconstrained results can qualify. All grid counts and numerical settings are choices.
* Integrate signed phi scaled by 2π/sin(0.0008) from the planar wedge to the full ring. Include boundary stress work and approximate inlet thermal diffusion. Local s = Cp ln(T/481) − R ln(p/24350000). Total h = Cp T + |U|²/2. At the computed outlet, continue to a uniform annulus by preserving mass, total enthalpy, axial thrust including pressure and angular momentum. Choose the subsonic root and use the area mean radius for final swirl. This thin annulus approximation neglects the small remaining radial pressure gradient. Remaining mixing adds the change in outlet entropy flux. The tabulated entropy production subtracts both inlet fluxes and boundary heat divided by supply temperature.
* Compare total pressures at a common total temperature because rotor work changes total enthalpy. Equivalent pressure loss = mixed total pressure × [exp(entropy rate/(outlet flow × R)) − 1]. For a local work equivalent use 100 × 481 K × entropy rate / (363 kg/s × 80306.31 J/kg), in efficiency points. The ideal drop is Cp × 545 × [1 − (253/443)^(R/Cp)]. This estimates lost work. Stage torque is outside this domain. Difference the points before pricing. It already includes the pressure spent by the leaking stream, wall dissipation and final mixing. Do not charge bypass, windage or mixing again.

## Raw rows

Copy run.py in a fresh directory on Debian 13 amd64 with Python, NumPy, curl, tar, bzip2, g++ and dpkg-deb. Running `python run.py` generates the geometry, compiles the solver, runs the checks, then calculates all pairs and the rounded case. `python run.py --bracket` runs the separate boundary cases, marked p for bar and s for swirl in m/s. `python run.py --checks` runs just the checks. `python run.py --report` reads completed cases again. For a different count use `python run.py --fins 4` in a separate folder. One through four are supported by this guessed envelope, and only three were solved. The solver agent ran the original command for the first tests, then called the same case functions serially as the sweep grew. The final checks, boundary option and report were executed separately. A fresh single invocation of the entire assembled sweep was not repeated. The case names use gap in micrometres after g, cells across clearance after n and an extra r for worn edges. These are simulated results from a solver agent. Timings are single core and exclude compilation and mesh generation.

First block gives CPU seconds summed across restarts. deltaLeak in kg/s and deltaPoint in efficiency points are changes since last_interval iterations ago. Residuals are initial linear residuals on the final iteration. maxU takes the largest component. The last 100 iterations are checked for pressure and turbulence clipping. The first 4000 steps on the middle mesh relax enthalpy. Continuations remove that relaxation and use DILU-preconditioned BiCGStab to recover energy balance. The grids continue for at least 8400, 10000 and 12000 iterations respectively. The script then stops after successive outputs agree within 0.003 kg/s and 0.004 points with mass below 1e−5 relative, energy below 2e−5 and pressure residual below 1e−4, or after five extensions. These are guessed screens. A small algebraic residual alone did not guarantee energy closure.

All flows are kg/s, all entropy rates W/K. The second block reports mass-weighted absolute total pressures separately from the work-equivalent loss in bar. Sseal stops at x = 11 mm, where even a negative local flux counts. The approximate internal split uses upwind entropy and the temperature gradient for conductive transfer. It leaves Stotal unchanged. Re-entry includes the resolved downstream flow and Stail, the latter only the mixing that remains at the numerical outlet. The third block gives area-mean static pressures in bar across the three crests, then independently integrated fluxes there, re-entry swirl in m/s, mixed static K, local density extrema in kg/m³, peak absolute Mach and housing y+ estimated from k. The final block uses 6.440 K per efficiency point, the layout ratio derivative from balance.md. last_interval_abs_sum_K adds the magnitudes of both last interval changes, scaled to K. It is a drift check, with no confidence probability assigned. The columns starting at common_step compare the two gaps at the latest step both saved, and give the previous matched price as well.

```text
gap rows, matched vertices, vertices total 4 4512 5424
gap rows, matched vertices, vertices total 6 10102 12166
gap rows, matched vertices, vertices total 9 22630 27238
name cells steps CPU_s last_interval deltaLeak deltaPoint mass_relative energy_relative p_res h_res maxU_res k_res omega_res bounds_last100 checkMesh
g240n6a 5798 10000 244.25 1000 -0.0005145 -0.003039 -6.007e-09 -5.256e-09 4.502e-06 4.474e-07 2.612e-06 1.756e-06 1.964e-07 0 True
g320n6a 5798 10000 273.48 1000 -0.0004828 -0.003192 -4.127e-09 -5.478e-09 4.241e-06 4.455e-07 2.436e-06 1.384e-06 1.895e-07 0 True
g240n4a 2525 8400 80.73 700 -0.000851 -0.002671 -8.378e-09 -7.181e-09 7.406e-06 6.377e-07 3.354e-06 2.33e-06 2.542e-07 0 True
g320n4a 2525 8400 80.92 700 -0.0009823 -0.002872 -5.876e-09 -7.704e-09 7.325e-06 6.505e-07 3.199e-06 1.891e-06 2.539e-07 0 True
g240n9a 13191 12000 854.96 1500 -0.0002741 -0.003731 -2.197e-09 -1.018e-09 2.561e-06 3.178e-07 2.063e-06 1.425e-06 1.577e-07 0 True
g320n9a 13191 12000 819.7 1500 -0.0002027 -0.003844 -2.481e-09 -3.345e-09 2.397e-06 3.141e-07 1.884e-06 1.114e-06 1.501e-07 0 True
g160n6a 5798 10000 252.46 1000 -0.0005554 -0.002688 -9.154e-09 -7.002e-09 4.357e-06 3.714e-07 2.598e-06 2.045e-06 1.834e-07 0 True
g80n6a 5798 10000 249.05 1000 -0.001393 -0.0003414 -7.061e-08 -8.785e-08 2.691e-05 3.088e-06 2.717e-05 9.334e-06 1.808e-06 0 True
g400n6a 5798 10000 246.05 1000 -0.0006182 -0.003294 1.01e-09 -1.569e-09 3.904e-06 4.211e-07 2.214e-06 1.087e-06 1.78e-07 0 True
g240n6ra 5798 10000 247.75 1000 -0.0001745 -0.002981 -2.217e-09 -2.295e-09 4.31e-06 4.366e-07 2.578e-06 1.578e-06 1.93e-07 0 True
g320n6ra 5798 10000 236.74 1000 -0.0001255 -0.003117 -1.367e-09 -3.761e-09 3.987e-06 4.247e-07 2.364e-06 1.238e-06 1.824e-07 0 True
name seal main out reverse_inlet rotor_kW p0seal_bar p0main_bar p0out_bar p0mix_bar loss_bar Sseal Sreentry_including_tail Stail Stotal points
g240n6a 5.752355 117.621970 123.374324 0.000000 63.338851 390.312291 249.751448 249.892556 249.592455 6.690342 556.754095 363.053889 53.812728 919.807984 1.517700
g320n6a 8.131640 117.531779 125.663418 0.000000 65.256434 390.647651 249.560506 250.252019 249.869503 8.444916 685.713134 491.528060 73.146241 1177.241195 1.942470
g240n4a 5.756031 117.634492 123.390522 0.000000 63.973760 390.383921 249.778038 249.885395 249.588221 6.738967 561.870185 364.671763 53.493063 926.541948 1.528811
g320n4a 8.114865 117.546870 125.661735 0.000000 66.125796 390.710666 249.592540 250.238152 249.860708 8.486557 691.745525 491.229743 72.613304 1182.975269 1.951931
g240n9a 5.741324 117.606713 123.348036 0.000000 62.392694 390.355618 249.719030 249.888566 249.588149 6.639026 551.554111 361.111605 53.857932 912.665715 1.505915
g320n9a 8.085655 117.518961 125.604616 0.000000 64.085345 390.667768 249.533257 250.247119 249.863079 8.366858 678.317426 487.703130 73.177645 1166.020556 1.923955
g160n6a 3.545772 117.683932 121.229703 0.000000 60.913451 389.997075 249.882441 249.624699 249.374891 4.921541 414.280944 253.476821 39.929191 667.757764 1.101813
g80n6a 1.578082 117.683341 119.261415 -0.029249 58.970541 389.546619 249.880762 249.395623 249.172479 3.193229 256.559339 171.470550 31.468064 428.029889 0.706257
g400n6a 10.621449 117.434732 128.056182 0.000000 66.784881 391.030423 249.354947 250.722809 250.225002 10.148994 802.434347 632.536106 97.477814 1434.970453 2.367728
g240n6ra 6.706203 117.586747 124.292951 0.000000 62.878156 390.439566 249.676919 250.032611 249.706843 7.380058 605.177674 415.169274 60.449276 1020.346948 1.683591
g320n6ra 9.104928 117.488984 126.593913 0.000000 64.959099 390.794002 249.469879 250.428140 250.009601 9.093607 724.539779 550.205274 81.268699 1274.745052 2.103353
name pFin_bar... leakFin... reverse_x11 x11_mass x11_Vtheta Tmix rhoMin rhoMax peakMach yplus_housing_min_med_max
g240n6a 281.071181 263.961840 241.055084 5.752355 5.752355 5.752355 -2.999583 5.752355 210.593306 485.700538 156.581206 220.458552 0.703430 428.017889 1071.460164 1298.883748
g320n6a 276.971831 261.772060 241.026895 8.131640 8.131640 8.131641 -3.270673 8.131640 217.921604 486.585223 157.081954 220.552064 0.738294 664.083012 1468.278674 1727.939432
g240n4a 281.294984 263.412980 240.392423 5.756031 5.756031 5.756032 -2.988404 5.756032 209.643340 485.713969 160.290972 220.344225 0.686859 644.317798 1595.108940 1897.419828
g320n4a 277.417721 261.519912 240.582486 8.114865 8.114866 8.114867 -3.275961 8.114867 217.083996 486.594500 160.758362 220.476767 0.715153 1006.296881 2204.576334 2567.801666
g240n9a 279.505946 264.183994 241.192743 5.741324 5.741325 5.741325 -3.039138 5.741325 211.242127 485.686988 153.109759 220.522088 0.712002 285.199403 713.353118 895.218886
g320n9a 275.834847 261.724572 241.222814 8.085655 8.085656 8.085656 -3.280057 8.085656 218.333659 486.557521 153.349057 220.601527 0.756549 440.868205 987.107378 1191.701269
g160n6a 286.519920 266.212927 241.032246 3.545772 3.545771 3.545772 -2.617138 3.545772 198.482334 484.828548 156.302474 220.332767 0.662283 232.637075 668.296268 871.675875
g80n6a 293.988632 269.402299 241.331289 1.578087 1.578063 1.578069 -1.979488 1.578074 180.004944 484.001518 154.581495 220.136969 0.582416 82.271590 293.826975 428.166863
g400n6a 273.919687 259.536638 240.972215 10.621449 10.621450 10.621450 -3.469471 10.621450 222.589280 487.460142 157.826636 220.639457 0.767100 934.925286 1884.437093 2172.304658
g240n6ra 275.135095 255.842000 232.366310 6.706203 6.706204 6.706205 -3.009371 6.706204 213.611318 486.043692 149.040770 220.480095 0.731171 457.333962 1082.884041 1294.183971
g320n6ra 273.611502 255.674061 234.681356 9.104928 9.104929 9.104929 -3.258841 9.104929 219.734429 486.918563 150.711409 220.565531 0.749711 697.602087 1490.237504 1721.272719
first second extra_leak extra_W_per_K extra_points fixed_ratio_K last_interval_abs_sum_K common_step common_extra_leak common_extra_points common_K prior_common_K
g240n4a g320n4a 2.358834 256.433321 0.423120 2.724891 0.035698 8400 2.358834 0.423120 2.724891 2.726189
g80n6a g160n6a 1.967690 239.727876 0.395555 2.547377 0.019508 10000 1.967690 0.395555 2.547377 2.562488
g160n6a g240n6a 2.206583 252.050220 0.415887 2.678315 0.036881 10000 2.206583 0.415887 2.678315 2.680577
g240n6a g320n6a 2.379285 257.433210 0.424770 2.735516 0.040125 10000 2.379285 0.424770 2.735516 2.736498
g320n6a g400n6a 2.489809 257.729258 0.425258 2.738662 0.041767 10000 2.489809 0.425258 2.738662 2.739321
g240n9a g320n9a 2.344331 253.354841 0.418040 2.692179 0.048786 12000 2.344331 0.418040 2.692179 2.692906
g240n6a g240n6ra 0.953849 100.538964 0.165891 1.068339 0.038772 10000 0.953849 0.165891 1.068339 1.067968
g320n6a g320n6ra 0.973289 97.503858 0.160883 1.036088 0.040626 10000 0.973289 0.160883 1.036088 1.035606
g240n6ra g320n6ra 2.398725 254.398104 0.419762 2.703264 0.039273 10000 2.398725 0.419762 2.703264 2.704137

name cells steps CPU_s last_interval deltaLeak deltaPoint mass_relative energy_relative p_res h_res maxU_res k_res omega_res bounds_last100 checkMesh
g240n4p365 2525 8400 77.51 700 -0.001081 -0.002729 -9.284e-09 -5.702e-09 9.495e-06 6.288e-07 3.562e-06 3.022e-06 3.062e-07 0 True
g320n4p365 2525 8400 77.34 700 -0.001241 -0.002969 -7.911e-09 -6.384e-09 9.552e-06 6.733e-07 3.482e-06 2.606e-06 3.148e-07 0 True
g240n4p415 2525 8400 77.91 700 -0.0007041 -0.002631 -5.849e-09 -7.075e-09 6.099e-06 6.328e-07 3.183e-06 1.845e-06 2.216e-07 0 True
g320n4p415 2525 8400 80.17 700 -0.0008134 -0.002827 -2.785e-09 -6.297e-09 5.923e-06 6.208e-07 2.975e-06 1.427e-06 2.176e-07 0 True
g240n4s210 2525 8400 82.53 700 -0.0004918 -0.002728 -1.058e-08 -1.187e-08 6.289e-06 5.818e-07 3.518e-06 1.871e-06 2.168e-07 0 True
g320n4s210 2525 8400 80.92 700 -0.0006264 -0.002746 -8.112e-09 -1.179e-08 5.716e-06 5.314e-07 3.108e-06 1.37e-06 2.009e-07 0 True
g240n4s270 2525 8400 80.87 700 -0.001852 -0.002618 -7.431e-09 -3.698e-09 8.719e-06 7.475e-07 3.048e-06 2.857e-06 3.189e-07 0 True
g320n4s270 2525 8400 77.17 700 -0.002267 -0.002947 -3.608e-09 -1.861e-09 9.638e-06 8.074e-07 3.165e-06 2.589e-06 3.58e-07 0 True
name seal main out reverse_inlet rotor_kW p0seal_bar p0main_bar p0out_bar p0mix_bar loss_bar Sseal Sreentry_including_tail Stail Stotal points
g240n4p365 4.883968 117.690945 122.574912 0.000000 58.820340 365.290440 249.897502 249.802628 249.516940 5.359618 420.145502 314.071572 48.650531 734.217074 1.211472
g320n4p365 6.902664 117.637225 124.539888 0.000000 60.594324 365.568137 249.783861 250.086089 249.735246 6.663069 511.836810 412.403475 64.533019 924.240285 1.525013
g240n4p415 6.537001 117.569469 124.106469 0.000000 68.640841 415.464742 249.640384 249.956952 249.651302 8.178918 710.649494 416.936828 57.508233 1127.586322 1.860538
g320n4p415 9.196674 117.454320 126.650994 0.000000 71.065788 415.838194 249.396565 250.393253 249.992135 10.389115 879.296463 574.157612 79.386201 1453.454074 2.398226
g240n4s210 6.313444 117.580727 123.894170 0.000000 77.690292 390.396773 249.664148 249.826968 249.556299 7.380047 643.889975 373.786605 52.969470 1017.676580 1.679185
g320n4s210 8.882089 117.469178 126.351266 0.000000 80.824217 390.727707 249.427923 250.148519 249.822817 9.275256 795.774637 502.437022 69.416625 1298.211659 2.142073
g240n4s270 5.080919 117.682377 122.763295 0.000000 51.103467 390.403005 249.879421 249.893070 249.585017 6.024011 476.382097 348.817184 51.744543 825.199281 1.361594
g320n4s270 7.180203 117.625978 124.806180 0.000000 52.377144 390.734640 249.760129 250.259728 249.857243 7.600694 583.170110 470.940414 71.565425 1054.110524 1.739302
name pFin_bar... leakFin... reverse_x11 x11_mass x11_Vtheta Tmix rhoMin rhoMax peakMach yplus_housing_min_med_max
g240n4p365 270.932445 257.501721 240.913722 4.883968 4.883968 4.883969 -2.572933 4.883968 206.636349 485.351821 160.275506 206.185935 0.655341 599.110023 1474.259495 1750.219611
g320n4p365 267.969710 256.085013 241.029633 6.902664 6.902664 6.902665 -2.824975 6.902665 214.546126 486.126029 161.147716 206.321666 0.679177 936.784314 2035.607350 2347.526076
g240n4p415 292.154390 269.799210 239.897813 6.537001 6.537001 6.537002 -3.356899 6.537002 211.684575 486.033297 160.077285 234.489098 0.714806 681.801953 1701.366358 2039.421364
g320n4p415 287.435576 267.463817 240.208671 9.196674 9.196675 9.196676 -3.673433 9.196676 218.788551 487.003368 160.389379 234.631324 0.744836 1065.387438 2382.547903 2769.044897
g240n4s210 288.854710 267.866039 239.962377 6.313444 6.313444 6.313445 -3.261651 6.313445 193.228257 486.047706 158.495056 227.968518 0.670388 643.661398 1573.498398 1899.606771
g320n4s210 284.380034 265.630509 240.245545 8.882089 8.882089 8.882090 -3.575779 8.882090 197.889513 487.019974 158.782973 228.063565 0.696773 1000.743625 2245.669490 2596.046071
g240n4s270 273.320081 258.827273 240.892941 5.080919 5.080918 5.080920 -2.659646 5.080919 224.319166 485.349312 161.793610 211.849672 0.715389 630.821277 1603.307525 1900.164036
g320n4s270 270.161715 257.336312 241.023880 7.180203 7.180204 7.180205 -2.915112 7.180204 234.524475 486.128936 162.919123 212.053157 0.740374 994.648516 2208.557587 2534.437041
first second extra_leak extra_W_per_K extra_points fixed_ratio_K last_interval_abs_sum_K common_step common_extra_leak common_extra_points common_K prior_common_K
g240n4p365 g320n4p365 2.018695 190.023211 0.313542 2.019209 0.036697 8400 2.018695 0.313542 2.019209 2.020757
g240n4p415 g320n4p415 2.659674 325.867753 0.537688 3.462709 0.035153 8400 2.659674 0.537688 3.462709 3.463968
g240n4s210 g320n4s210 2.568644 280.535079 0.462888 2.980999 0.035253 8400 2.568644 0.462888 2.980999 2.981115
g240n4s270 g320n4s270 2.099284 228.911243 0.377708 2.432438 0.035839 8400 2.099284 0.377708 2.432438 2.434558
```
