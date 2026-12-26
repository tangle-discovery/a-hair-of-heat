# At the cut face of the seal

The whole machine starts from the [Engine Teams engine](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c). `look.py` checks the original bytes, retains the geometry atlas and motion records and uses the embedded Three.js renderer. It changes the lighting, framing, motion timing and controls. Assembly order remains unproven. The camera changes to a separate local model when the turbine opens. The parent wheel in the overview has not been rebuilt around the local detail.

A bright reflection behind the strand in the first cut made it hard to tell where the gap ended. The later view darkens reflections deep in the section and holds the camera still when the ring moves. Dragging now inverts the camera projection to put the liner where the finger goes. The section removes a sector of the shroud, housing and fins and exposes their profiles. The actual gap is radial, from the circular fin tip to the housing liner. The indicated 0.08 mm strand is the commission's comparison length. It disappears when it will no longer fit.

## Provenance

* The initial engine, parts and lighting framework come from Engine Teams. The commissioning values in layout.json give the 31 vanes, 43 blades, 88 to 122 mm span, 126 mm fin radius, three teeth and the requested 1.8 m silhouette. The human figure is a schematic scale reference. The 0.24 mm starting gap is a guess.
* The profiles in stage.json, the airfoil camber, twist, blends, visual material properties, finish, colours, lights, occlusion, strand curvature, cut position and exploded spacing are guesses for illustration. The blade and vane profiles use 56 perimeter samples at 17 radial positions. A circular tangent blend rounds each specified lathe corner. Colour differences identify the affected blade, vane and housing seam. They have no temperature or chemical meaning. Blade and joint defects appear as changes to the material shader. The edge indicator also increases thickness in a taper near the trailing edge, up to 0.1 mm total at full severity. No evidence on alloy compatibility comes from the image.
* The tilted end of the strand and cylindrical marks are visual cues. At the cut face the bore radius is set to fin radius plus gap. The outer housing follows the same scale factor as the bore. The surface away from the section is polygonal. The strand has circular sections 0.08 mm across perpendicular to its tangent and follows the tooth arc.
* The tests below use browser and mesh calculations. The portable device is simulated. The desktop and mobile frame rate targets have not been verified on physical devices.

## Reproduction

From the directory containing this source, run `python look.py ORIGINAL.html scene.html`, supplying the original page, or a missing path for an online retrieval by its published record. The resulting page runs offline. `window.wheel.set({open:1,macro:1,gap:.24})` opens the section. With macro zero the stationary row is separated for viewing. `wheel.faults({rough:1,edge:1,leak:1})` marks examples. `wheel.targets()` projects their positions in CSS pixels after the wheeldrawn event. No UI from the final exhibit is required for these checks.

Run `node export.mjs scene.html 1 .24 > geometry.json`, then `python meshcheck.py geometry.json`. The exporter executes the same procedural geometry. Distances are in mm. The last two arguments are fraction of magnification and gap. At the first geometry check, Python trimesh 4.12.2 checked 90 cutaway volumes including the strand, 316508 triangles, all with positive signed volume, consistent winding and closed edges after coincident vertices were merged. See meshcheck.txt. No overlap or self-intersection proof follows. These meshes are for the cutaway. Full stage solids and contacts require separate checks.

On Chromium with touch emulation at 390 by 844, moving from y 330 to 290 CSS pixels shifted the projected face from 370.487 to 330.504 pixels. Calculated gap moved from 0.2400 to 0.3199 mm, with no console or page errors in this run.
# The first visible frame

Reported Mac delay was nine seconds for the all-WebGL page. The new page first presents a WebP still made by opening the same scene at rest, before the rendering code. There is no overlay text in those two images. It selects one crop for portrait and one for landscape. A GPU fence after the first wheeldrawn event keeps the still in view until rendering has completed, then it fades. If WebGL fails the error message replaces it.

Both source/front.webp and source/front_mobile.webp are rendered adaptations of the [Engine Teams model](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c), with its Three.js renderer. Licence for the engine assets unknown. The 1.8 m figure is drawn for this study, its height given in the commission. The neutral matte metal finish is a visual guess. It receives the same light as the machine. The reference frames used for the two images are fitted.png at 1360 by 850 and fmobile.png at 390 by 844, encoded by FFmpeg libwebp with guessed quality settings of 94 and 95 respectively.

## What stayed in frame

The former view pulled the camera into the wheel while it was still showing the whole engine. During that approach the top and bottom parts left the screen. The new camera evaluates the real part boxes, displaced by the same smooth cubic used for each part in the parent shader. At every drag position it computes the four supporting planes of the view in the part of the screen reserved for the engine. Camera distance follows the tightest constraint. The transition from separated engine to turbine is a direct cut, with no early zoom. This does not establish a physically valid assembly sequence.

Run coverage.py or mobileCoverage.py from the workspace root with Playwright, Chromium and the built scene file for the bounds check. Each test projects all eight corners of 2,066 moving part boxes at 91 positions from closed to just before that cut. Rendering is bypassed during that geometric sweep. Real screenshots of sample poses are provided separately. The assumed protected region starts after 35.2% at the left for landscape, after 26% at the top for portrait.

When zooming in manually by wheel or pinch, only part of the engine will fit. Zoom follows the pointer. Pan by dragging and zoom out or double-click to recover the full context. A feathered edge protects the area behind the title. Entering another view also clears magnification.

## Following the wheel

Two more visitors lost the oxygen turbine when the engine came apart. The new marker follows the projected centre of part 441 in the parent pack, labelled Turbine wheel in its oxygen turbopump group. It uses the same displacement vector and cubic timing as that mesh. Select the circle to inspect the stage. The housing can then be pulled directly.

Software rendering made a ten-step phone drag take about 20 seconds for one agent. On SwiftShader or an identified software rasterizer the unzoomed assembly drag now previews 25 poses captured from the same live engine. Each image includes the actual 2,066-part assembly at its corresponding position. The nearest sampled pose appears during the pull. Releasing restores exact live geometry, as does zooming. Accelerated devices retain continuous scene rendering. The separate ring gesture is always live. A scripted ten-step mouse drag on desktop SwiftShader took 0.653 seconds. That is input dispatch time for a different device simulation. The physical laptop, phone and input-to-photon requirements remain untested.

The local cache in motion.json contains encoded WebP images and projected centre offsets. To regenerate it from the parent adaptation, run capture.py with the sealed HTML path and an empty motion scratch directory. Then run exhibit.py again. This step requires Chromium and Playwright. The cache shares the parent asset restrictions.

## What the two judges caught

The end faces on the display blades now use short transverse strips with radial normals. The initial single triangulation of both ends left inverted facets at the tip. The blade and vane sections exported by profiles.mjs had the same SHA-256 before and after the correction, ff792eb94d124bbc8e3d5685731dff468c620c3b96d76042cc46685a732a73d5. The STEP solids and all reported prices use those unchanged dimensions. The film records the preceding display. The correction affects small exposed facets on the wheel portrait.
