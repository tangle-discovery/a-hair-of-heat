# A hair of heat

The [Engine Teams engine](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c) made it possible to follow the oxygen through a whole machine. This study asks what a small clearance costs in heat. Start with price.md, rain.md and the failed tests in blind/misses.md and second/misses.md. See REPEAT.md to regenerate the figures and change the number of fins.

Opening the running gap from 0.24 to 0.32 mm costs **0.18 to 3.46 K** at the inferred original throat. The 10,000 calculated scenarios span different loss assumptions. They supply no confidence level. The two flow codes agree that more gas slips through, but the extra work lost has not converged. There is no proven narrowest band.

With a redrawn throat, a 230 bar chamber and 10% reserve, the equilibrium gas limit with a guessed 5% cold patch is **517 to 547 K**. Warm, dry metal and an assumed fog penalty permit **502 to 508 K**. At a guessed cold-side to hot-side conductance ratio of 0.25, dry metal alone needs **535 to 576 K** before any fog penalty. A surface exposed to the gas could collect ice. See the separate histories in rain/. No evidence establishes a minimum for the actual machine. The illustrated wheel fails the structural screen.

## Where to look

* layout.json and stage.json give the inherited dimensions and guessed additions. ports.json is the SI interface to the matched reference case. The geometry hash is SHA-256 of the concatenated layout and stage files, in that order. The flow codes use separate numerical sections with their own generator hashes.
* reference.py solves the two shafts. response.py eliminates the secondary equations offline. price.js solves the remaining scalar work balance live. Its nominal flow coefficients are held fixed for each gap comparison. The browser cannot recompute equilibrium for arbitrary new geometry. Use sample.js for the 10,000 paired draws in engines.csv. The daily case samples the same deterministic row.
* benchmark.py and independent.py check the separate, simplified example in which the gain shrinks to a sixth. extras.md explains the four other prices. The report on the two blind attempts includes the public timing failure, every covered miss and missing cases.
* stage/ and seal/ hold input generators and numerical histories. Look in metal/data for structural checks, geometry/ for watertight solids and round-two/ for the four larger grids, still unrun. The archive contains the input decks. MULTALL itself must be fetched separately by its script.
* To generate the page use `python exhibit.py`. The script reads the published parent when a local verified original is absent. Once generated, the page works offline. Drag the machine apart and back, or use the arrow keys. In the wheel view lift the ring or guess on the thermometer. Escape returns to the engine. The evidence button opens the assumptions and failed tests. Assembly order is illustrative.

## Rights and scope

LICENSE-MIT and LICENSE-APACHE in the folder above cover the original scripts and documentation contributed here. Engine Teams retains its original work. The parent research record supplied no separate license. The bundled page, the moving views in motion.json, the two front views and film contain material from that work. This study grants no new rights to them. See lineage.md. Three.js remains under its [MIT license](https://github.com/mrdoob/three.js/blob/dev/LICENSE). The package uses the public references in the reports under their own terms. It does not distribute the flow solver programs. The scripts fetch the named versions from the authors or Debian and check their digests.

All hardware dimensions without a cited source, loss-law ranges, thermal boundary conditions, contact conditions and material finishes are guesses. Numbers output by the study are calculated. Experimental readings belong to their cited published tests. The visit and timing reports identify agent observations. Physical test data for this engine are absent.

## Reading the review

The independent judge in distance.md saw the preceding page and film. The repair screen now calls out its separate 0.24 mm reference, and the rain screen identifies the redrawn throat. The revised rotor portrait addresses the surface criticism. These changes leave the engineering verdict unchanged. See records.json for the gate-by-gate evidence.

The final portrait and browser geometry correct inverted closing triangles that the first volume check missed. The new [visual comparison](plates.md) covers a 760-pixel view. See the [checks](gates.md) and use `python verify.py` to check the local files before making changes. The [flow audit](round-two/README.md) explains how a stage can deliver more power and less work per kilogram simultaneously.

[Check both shafts](paired.md) follows one repair through three equilibrium crossings. In the exhibit choose the repair, then “Check both shafts”. The new result keeps 13% to 21% of the fixed-ratio saving. An exposed wall can take over from dew when its cold-side conductance reaches 17% to 19% of its gas-side conductance under the assumed 60 K recovery. The independent review preceded this comparison.
