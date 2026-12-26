# What the solid check covered

The cutaway hides a sector, and the stationary row moves back so the visitor can see inside. For the interference check the rings close and the rows return to the original axial positions. The comparison hair is absent.

The calculated stage at the guessed 0.24 mm clearance has 89 solids. Open CASCADE imported 89 valid solids from the STEP file. Combined volume changed from 1,088,294.928 to 1,088,294.938 mm³ on import. Before the file conversion, all 3,916 distinct pairs were covered by symmetry, bounding boxes and intersection tests. The total detected overlap was zero mm³ at solver tolerance. This checks the local model only. Interference among the 2,066 original display parts remains untested.

profiles.mjs executes the cross-section functions from stage.js. solids.py revolves complete sections, reconstructing round corners with circular arcs. The liner and housing share the same radial scaling as in the page. Their corner arcs are refitted through three scaled points. Periodic interpolants pass through 56 points on each of 17 blade and vane stations with ruled surfaces between them. A 0.003 mm trim on each end avoids tangent ambiguity against the hub and shroud. That numerical trim leaves a seam. Neither the seam nor these separate solid bodies model a load-bearing joint. Counts, radii and section assumptions are in layout.json, stage.json and stage.js. All profiles and material appearances beyond inherited dimensions are guesses.

Each stationary solid of revolution sees the same rotor-blade geometry up to rotation. The same reduction applies to vanes. The two airfoil rows are axially disjoint. Within each row only distinct pitch separations through half a turn need testing. The multiplicities in contacts.csv must sum to the full pair count. Re-imported volumes and SHA-256 digests are in solids.json. File headers include a generation time, so compare the cross-section hash and geometry hash when rebuilding.

Run node profiles.mjs to inspect the sections. Run python solids.py with Node, NumPy and cadquery-ocp-novtk 8.0.1.1.0 to regenerate the full assembly, contact table and round-trip check. Geometry SHA-256 is 75fcca448bd53b7c8c94fb6d5a2a628a3319a7e2f4d6eeaedf858883b31fb0c9.

## A fourth tooth

Run `python remix.py 4 alternate` in the source directory. The variant had 90 valid imported solids and no detected overlap in 4,005 pairs. Its inferred-throat range became 0.180 to 2.993 K. The redrawn estimate became 0.228 to 5.033 K. The test reuses the response table because the baseline bypass and nominal efficiency remain fixed by assumption. It changes the two analytic leakage calculations. The static slope has no fin-count term. The resulting band is an example of change propagation only. It carries no new flow validation. The separate geometry hash is 4f60cd31e753d306d64a9e7330ba91f7a2981d18bee074dfdaa6ae0cd07b5236.

A second run of the four-fin command imported 90 valid solids again. See geometry/four.json. An offline Chromium check opened the rebuilt page and read both +0.18 to +2.99 K and +0.23 to +5.03 K after adding one hair. The geometry digest matched the one above. This is a propagation test only. It reuses the original thermodynamic response and does not validate the altered stage.
