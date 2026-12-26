# The full wheel calculation

Guessed geometry. This study has a separate numerical geometry. Its input generator SHA-256 is e71a371874fbf2e800a36eb0e89a04a5e71d46269274646086665e505204a35e.


**Added bypass was 1.487 to 1.490 kg/s for 80 micrometres. The temperature cost remains unresolved.** The coarse to fine comparison changed the conclusion. The bypass increment hardly moved but the last temperature estimate changed by 195% from medium to fine relative to the fine result. The 15% gate failed. The full 0.87 to 3.29 K spread below describes numerical drift across grids and their last five reports. It cannot stand in for a physical uncertainty band. No averaging across methods.

|Cells|Added bypass kg/s|Total efficiency change, points|Conditional K at last print|Last five K|Leak alone K|
|---:|---:|---:|---:|---:|---:|
|99,792|1.48714|−0.31511|1.78663|1.527 to 1.787|2.08051|
|199,980|1.48947|−0.45645|2.57218|2.360 to 3.286|2.07958|
|399,168|1.49002|−0.15606|0.87139|0.871 to 2.495|2.07684|

The six runs gave 366.64 to 369.04 kg/s entering, 251.81 to 252.21 bar total out and 27.05 to 27.50 MW. The wheel misses its 363 kg/s, 253 bar and 21 MW targets. At 21 MW the trial section screens at 305.1 MPa. Under the computed loads the same proxy gives 393.0 to 399.5 MPa, exceeding the guessed 350 MPa filter. Efficiency at these Reynolds numbers remains unvalidated.

Mass mismatch is 0.478 to 0.626% and the magnitude of the energy mismatch is 0.415 to 0.544% of inlet enthalpy flux. Both fail 0.01%. On the fine pair the flow rose by 1.003 kg/s, specific work fell, and the reported shaft power rose 25.15 kW. The apparent energy defect changed by −65.20 kW, larger in magnitude than the power change. A sign claim about actual engine power is unsafe. The residual uses inlet mass times inlet enthalpy minus outlet mass times outlet enthalpy minus reported work. Since mass does not close, its value depends on the enthalpy datum.

The six comparison runs used 967.059 CPU s and 1100.547 s wall. All solver runs with saved stats, including the two nozzles, six pilots and both starting fields, used 1251.708 CPU s before quick repeats. Two additional quick checks used 13.229 solver CPU s combined. An early failed launch used 0.004 CPU s. One solver at a time pinned to one core. All solver time stayed below 7000 CPU s. No combined timing for all Python preparation and diagnostics is on file.

## Reproduction

Use stage.py in an empty directory under Linux. Install gfortran, util-linux script, Python with numpy 2.4.4, pandas 2.3.3, scipy 1.17.1, CoolProp 8.1.0. Run python stage.py --check for both nozzle tests and the screen. The full command is python stage.py. The script retrieves the source and common block locally from [MULTALL author's download](https://sites.google.com/view/multall-turbomachinery-design/to-download-the-system) and pins the SHA-256 of each file. No solver source or executable is included here. Compiler used for the runs was GNU 14.2.0 via the Debian gfortran-14-x86-64-linux-gnu_14.2.0-19_amd64.deb frontend, gcc -B with its extracted f951 directory and the installed libgfortran 15.3.0 shared library. Options -O3 -std=legacy -w -mcmodel=medium. Time to compile was 29.752 s wall, 29.204 CPU s. The first run failed opening /dev/tty at line 91. A pseudo-terminal let the unmodified executable run.

## Nozzle

Guessed smooth subsonic annular contraction, inviscid, 105 mm mean radius, 10 to 8 mm high, 80 mm transition with 20 mm parallel ends. The 60 sectors have zero blade thickness and zero camber. The 10 × 91 × 10 grid counts nodes. The exact comparison assumes uniform axial velocity at the exit. Solve s₂ = s₀ at imposed back pressure. Multiply exit density and annulus area by √[2(h₀−h₂)]. Ideal gas test uses cp 1004.5 J/(kg K), gamma 1.4, total 100 kPa and 300 K to 80 kPa. Real gas uses 44.1 MPa total at 546 K to 35 MPa static. Signed error in %. Both inlet and outlet must miss by under 0.5%.

```text
exact 1.0084582909972593
{'case': 'nozzle', 'rc': 0, 'cpu': 3.697601, 'wall': 3.8054065480828285}
in,out kg/s [1.0083499 1.0083487] error % [-0.01074819 -0.01086718]
EMAX,EAVG,ECONT-0.58053E-04 0.10144E-04 0.29802E-05 FLOW 0.10084E+01STEP 2400AT    1   29    7
LUT min/max [6.00000000e+01 2.15000000e+05 3.67674713e+06 2.48551637e+02
 4.74938341e+03 1.39658277e+00 1.00000000e+00] [4.20000000e+02 5.35000000e+05 1.13252265e+08 7.35153165e+02
 5.95663327e+03 2.32704933e+00 1.00000000e+00]
real exact 334.07638667181953 564777.3185977341 269.5807032348454 235.8757034717906 36006.16258118977 513.3660867977259
{'case': 'realnozzle', 'rc': 0, 'cpu': 6.476691, 'wall': 7.048727724235505}
in,out kg/s [334.095856 334.09552 ] error % [0.00582781 0.00572723]
EMAX,EAVG,ECONT 0.41499E-04 0.79583E-05 0.36359E-05 FLOW 0.33410E+03STEP 2400AT   10   46    1
  INLET AND EXIT STAGNATION PRESSURES   =    44152092.0       44262172.0    
8c719184843afd1698c30b8258493fcf17f160256a7d7778a4d1b4adbb8a4cc0  props_table.dat
```

## Wheel inputs

Engine Teams' [parent](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c), commission D and layout.json give 31 vanes and 43 shrouded blades at 27,000 rpm, mean radius 105 mm, height 34 mm and tip 122 mm. The layout's provisional 21 and 22 mm axial chords, 3 mm row separation, 126 mm seal radius, three fins and 0.24 mm initial clearance are guesses. Add 0.08 mm once. Sweep the built-in MULTALL 20.9 shroud extraction, friction and re-entry model. SHROUDFLOW uses local circumference, 0.6 contraction and inverse square root of fin count. Scale its input clearance by 126/122 to preserve flow area. Friction still acts at 122 mm. Both surface coefficients 0.005 and injection angle 45 degrees follow the author's manual, cards SHRD2 and SHRD3. Guessed viscosity 36 μPa s, smooth walls, fully turbulent mixing length model 100. This treats the seal as a source term. It cannot resolve individual fins, runout or wetting. The shaft work already sees bypass and mixing.

A 1% guessed inlet duct total pressure loss reduces 445.4545 bar to 441 bar at fixed enthalpy. The total enthalpy from HEOS at 546 K and 441 bar is 564.777319 kJ/kg. Mixture of 0.931 oxygen, 0.046 water, 0.023 carbon dioxide in mole fractions was rounded from the coupled team's water estimate and an assumed two waters per carbon. Frozen single gas phase forced in CoolProp. Tabulate pressure, temperature, entropy and isentropic index ρa²/p against density and internal energy with dry fraction 1, 121 × 129 samples. No rain physics. Hub exit static pressure 243 bar is guessed to approach 253 bar total. Radial equilibrium sets the rest. Mass and work are predictions. They are compared with 363 kg/s and 21 MW.

## Bending before ranking

Screen all 5,000 tuples of mean radius, height, axial chord, root thickness and exit swirl. Bounds 85 to 105 mm and 20 to 34 mm are from D. Other ranges are guesses. At required work w, mean speed U and flow m, moment per blade is (mw/43U) times half span. Divide by rectangular section modulus bt²/6. Reject above 350 MPa, an arbitrary filter with no material meaning. Twisting, root detail, centrifugal stress, fatigue and pressure loads beyond mean torque were not tested. Flow calculations retain every row and only rank those passing. Use 240 and 185 kg/m³ at rotor entry and discharge, respectively a guess and D. Euler turning is w/U, station velocities follow continuity. Rank on 7% vane exit and 9% rotor relative exit kinetic energy plus all exit swirl energy, guessed. Ties are possible. Retain the parent even though a different radius ranks better. At the reference b=22 mm, t=5 mm and zero exit swirl, the three velocity angles suggest the guessed blade angles 73, −57 and −74.5 degrees. Rotor twist offsets local speed relative to the mean. The profile is an analytical trial section. No CAD extraction is claimed.

```text
screen total,pass,peak,low MPa 5000 3536 681.8143216911059 119.20379215211427
fixed reference r h chord t ct MPa v2 v3 c2 a b2 b3 loss
[ 1.05000000e-01  3.40000000e-02  2.20000000e-02  5.00000000e-03
  0.00000000e+00  3.05075014e+02  6.74290900e+01  8.74755763e+01
  1.94863720e+02  7.09127406e+01 -5.65368621e+01 -7.35824376e+01
  5.79869980e+03  1.00000000e+00]
smallest surrogate [ 8.50000000e-02  3.40000000e-02  1.90000000e-02  6.00000000e-03
  0.00000000e+00  3.03028587e+02  8.32947583e+01  1.08058065e+02
  2.40714007e+02  7.09127406e+01  2.62879706e-01 -6.57903505e+01
  5.39546094e+03  1.00000000e+00]
0723c12d97482e47cb309e0351f7b9e443d41baac97cdd525b522dc8855b05ba  bending.csv
7696b15ad32a7becc6bd45a2f9be74ac146f65deb902ce1752d0425dfab184aa  meanline.csv
```

## What changed during the trial

The available workspace had no stage.py. This is a new experiment. The early 17,640-cell pilots in pilots.md used the same frozen gases. The first, trial, alternated between two inlet flows. A lower CFL in stabilize reduced this. The alternative time-step scheme in sss produced NaN at step 525 and stopped at 531 despite returning status 0. Checking for finite output was added. Changing multigrid factors, smoothing blade-end spacing, and finally including rotor twist led to a closer inlet flow in twist. That run gave 362.772064 kg/s in and 367.884003 kg/s out. It failed mass closure.

The 99,792-cell cold start c24 went unstable at the discharge. At step 3290, the largest error was near the exit and the maximum continuity residual was 0.050473. Initialising from that flow, changing exit wave fraction to 0.10, pressure extrapolation to 0.55 and smoothing by 0.04 over ten planes for 3,200 steps gave cbase with residual 0.011434. Both values are fractions. Both gaps start independently from this same cbase state. The larger grids use linear interpolation of each restart field in computational coordinates with the blade edges and row boundaries kept aligned. Each comparison uses the same number of steps at both gaps. Residuals EMAX and EAVG are the signed largest and mean absolute percent change in meridional speed normalised by the reference speed. ECONT is peak corrected local flow mismatch divided by inlet flow. The more permissive native solver threshold does not establish the commission's 0.01% balance. The paired values use fixed iteration budgets, without a convergence claim.

For each snapshot, divide actual enthalpy drop by HEOS isentropic drop from 44.1 MPa to the printed mass averaged exit total pressure to get a second total efficiency. A separate final check integrates the saved density, momenta and energy one plane before exit. It recovers temperature from density and internal energy and solves equal entropy with total enthalpy for total pressure at each point, then weights by axial mass flux. This catches an error in the reported total state independently of the table. The kWcheck column checks printed work against inlet flow times enthalpy drop, an arithmetic check only.

For a conditional price, hold specific work fixed, and compare both efficiencies at 25.3 MPa total discharge. Solve for the temperature restoring that work with the larger gap. Hold each efficiency fixed with temperature. Include the upstream isenthalpic duct at fixed pressure loss. This is a frozen stage price. It excludes shaft rematching, a varied throat constraint, pump changes and rain. The separate leak-only diagnostic replaces efficiency by the fraction retained. Do not add it to the paired result. Both depend on the same shroud model.

## Run records

The files in data contain the full inputs, every five-step residual line, extracted solver outputs and the numerical histories. verification.md has both nozzle cases. pilots.md includes every failed small run. seeds.md holds c24 and cbase. coarse.md, medium.md and fine.md hold the paired runs. meanline.md has all 5,000 rows. For the nozzles, quick repeat python stage.py --check completed in 10.291 s and again in 10.769 s. The regenerated LUT and meanline files matched the originals byte for byte. For the stage, python stage.py --summary cmf reports the three grid pairs from existing outputs.

Total and static pressures in the table are in Pa, enthalpies in kJ/kg, flow in kg/s, efficiencies as fractions, leak and mass imbalance in percent, shroud friction in watts. Changes are larger gap minus datum. dTT is in percentage points. dErr is the change in exit minus inlet discrepancy in kg/s. checks counts field range inspections. bad sums their four out-of-range counters. changes counts solver alterations to LUT entries.

The archive includes extracted histories. Full solver printouts and the generated lookup table are omitted. Regenerate the table with stage.py. The full script was run in stages. The cold start originally used a 6,000-step ceiling with manual stop at 3,290. The script sets that ceiling to 3,290 directly with the same 1,000-step change schedule. No full clean rerun is on file. The final quick check and the three-grid summary ran successfully.

## Numbers from python stage.py --summary, field integration and last check

```text
case,rc,cpu,wall,step,pt1,pt2,p1,p2,m1,m2,h1,h2,tt,ts,kW,pct,W,kg,err_pct,kJkg,kWcheck,checks,bad,changes,emax,eavg,econt,flux_kW,flux_pct,bend_MPa
c24run,0,59.563005,82.2327388,2400,44100412,25185216,43598808,24343640,366.63504,368.931366,564.777283,490.959656,0.903668463,0.85591954,27064.1406,1.21933985,-74119.3984,4.47052715,0.626324751,73.817627,-0.0119721499,48,0,0,0.01786,0.0011322,0.0098547,-1127.4154,-0.544468517,393.171099
c32run,0,53.099438,55.1731724,2400,44100404,25180508,43596040,24339982,367.64859,369.948792,564.776978,491.195038,0.900515556,0.852997899,27052.3086,1.62047887,-71463.2266,5.95766772,0.625652338,73.58194,-0.0121095354,48,0,0,-0.017604,0.00111,0.0097929,-1129.85992,-0.544145087,392.999211
m24run,0,124.449708,221.866586,3200,44100400,25201780,43597156,24344866,367.300842,369.385651,564.7771,490.457794,0.910834193,0.861837804,27297.5586,1.21817589,-74276.5156,4.4743703,0.567602565,74.319306,-0.0149293443,64,0,0,0.013423,0.00067845,0.0075881,-1022.52575,-0.492918651,396.562051
m32run,0,140.398172,147.284505,3200,44100452,25198476,43594344,24342742,368.333649,370.09433,564.777527,490.815491,0.906267583,0.857586682,27242.6934,1.61914122,-71718.9844,5.96384194,0.478012532,73.962036,0.0132073493,64,0,0,0.013494,0.00065588,0.0077107,-864.156302,-0.415406702,395.765004
f24run,0,293.067218,296.226097,4000,44100464,25219024,43595228,24348144,368.039093,369.984558,564.778015,490.131409,0.915926695,0.865858018,27472.8633,1.21660197,-74236.4062,4.47757086,0.528602813,74.646606,0.00586776834,80,0,0,0.0089931,0.00069349,0.0062089,-953.527634,-0.458734654,399.10877
f32run,0,296.48147,297.763736,4000,44100400,25220620,43592340,24347218,369.042328,371.120209,564.776794,490.265015,0.914377749,0.864252031,27498.0117,1.61704814,-71644.0859,5.9675921,0.563046795,74.511779,-0.0113144185,80,0,0,0.0097171,0.00069082,0.0061506,-1018.72367,-0.488768686,399.47411

grid,cells,dLeak,dTT,dkw,dFlux_kW,dK,meanK,minK,maxK,leakK,dErr
c,99792,1.48714057,-0.31511432,-11.832,-2.44452316,1.78663337,1.6223587,1.52738101,1.78663337,2.08050639,0.003876
m,199980,1.48947164,-0.456448525,-54.8652,158.36945,2.57218454,2.86586704,2.35990243,3.28580975,2.07957685,-0.324128
f,399168,1.49002124,-0.156058304,25.1484,-65.1960402,0.871388023,1.51413033,0.871388023,2.49464021,2.07683885,0.132416

dLeak relative last pair change % 0.036885380237923114
dK relative last pair change % 195.18245283479183
meanK relative last pair change % 89.27479207393954
leakK relative last pair change % 0.1318349760261807
pricec.log:exit c24run step 2400 kg/s,H,pt,Tt,T,eta_tt 368.94124329871806 490953.7140680711 25182558.24507118 476.62580716842206 472.2274651463193 0.902950806192261
pricec.log:exit c32run step 2400 kg/s,H,pt,Tt,T,eta_tt 369.95905056266264 491190.24372443306 25177874.6026427 476.83558781018473 472.4396965131618 0.8997912802830683
medium.log:exit m24run step 3200 kg/s,H,pt,Tt,T,eta_tt 369.3863924361954 490452.4782211107 25198953.459931586 476.1847993463554 471.71286547962563 0.9100247260851995
medium.log:exit m32run step 3200 kg/s,H,pt,Tt,T,eta_tt 370.09751964776154 490809.8520652566 25195677.532991122 476.5039056045306 472.0341756677021 0.9054614005920694
fine.log:exit f24run step 4000 kg/s,H,pt,Tt,T,eta_tt 369.9828205684133 490125.6481319005 25216161.279386636 475.9002097834169 471.3610352439806 0.9150224121142302
fine.log:exit f32run step 4000 kg/s,H,pt,Tt,T,eta_tt 371.1202589041634 490260.0909277776 25217753.187042013 476.02149385402646 471.4676205889699 0.9134665809639517
exact 1.0084582909972593
{'case': 'nozzle', 'rc': 0, 'cpu': 3.795784, 'wall': 3.853245224803686}
in,out kg/s [1.0083499 1.0083487] error % [-0.01074819 -0.01086718]
LUT min/max [6.00000000e+01 2.15000000e+05 3.67674713e+06 2.48551637e+02
 4.74938341e+03 1.39658277e+00 1.00000000e+00] [4.20000000e+02 5.35000000e+05 1.13252265e+08 7.35153165e+02
 5.95663327e+03 2.32704933e+00 1.00000000e+00]
real exact 334.07638667181953 564777.3185977341 269.5807032348454 235.8757034717906 36006.16258118977 513.3660867977259
{'case': 'realnozzle', 'rc': 0, 'cpu': 3.5809019999999996, 'wall': 3.6478416230529547}
in,out kg/s [334.095856 334.09552 ] error % [0.00582781 0.00572723]
screen total,pass,peak,low MPa 5000 3536 681.8143216911059 119.20379215211427
fixed reference r h chord t ct MPa v2 v3 c2 a b2 b3 loss
[ 1.05000000e-01  3.40000000e-02  2.20000000e-02  5.00000000e-03
  0.00000000e+00  3.05075014e+02  6.74290900e+01  8.74755763e+01
  1.94863720e+02  7.09127406e+01 -5.65368621e+01 -7.35824376e+01
  5.79869980e+03  1.00000000e+00]
smallest surrogate [ 8.50000000e-02  3.40000000e-02  1.90000000e-02  6.00000000e-03
  0.00000000e+00  3.03028587e+02  8.32947583e+01  1.08058065e+02
  2.40714007e+02  7.09127406e+01  2.62879706e-01 -6.57903505e+01
  5.39546094e+03  1.00000000e+00]

real	0m10.769s
user	0m10.478s
sys	0m0.165s
```
