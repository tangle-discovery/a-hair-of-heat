# An opened wheel

A closer view of the stage derived from [Engine Teams](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c). Look from below the bronze housing toward the three seal teeth. The shroud is cut away to expose the tips. The display moves the stationary row back. All of that spacing is illustrative. Lamp shape, finish and colour are visual guesses. No light is emitted by the gas.

The local geometry is exported by the browser scene functions. Mitsuba traces a path through a shared environment of soft light boxes. An Intel Open Image Denoise pass uses surface normals. There is no photographic background. The scale applies to the geometry, including the 80 µm reference hair in the detail. Geometry SHA-256 is 75fcca448bd53b7c8c94fb6d5a2a628a3319a7e2f4d6eeaedf858883b31fb0c9. The display meshes have a different byte representation and include the opening cut.

The first wheel at 2,400 pixels used four batches of four samples per pixel. A visual agent saw the wheel beside a [NASA Glenn photograph](https://commons.wikimedia.org/wiki/File:COMPRESSOR_TURBINE_ROTOR_OF_LOW_COST_ENGINE_-_NARA_-_17426873.jpg) at a width of 760 pixels. It identified the rendered wheel, judged the silhouette clean and reported repetitive blade reflections and a slightly clay-like hub. The visual gate remains open.

The detail at 2,400 × 1,728 used five batches of two samples per pixel. The same lamp, camera exposure adjustments for the macro lens, seed offset per batch and the same nominal 0.24 mm clearance were used. The fin crest is 0.25 mm wide. The orange strand is 0.08 mm thick. The illustrative colour is guessed.

Repeat with Mitsuba 3.10, NumPy, SciPy, Pillow and oidn 0.2.1. After building the page, run the following from the repository root with the source files in the current folder. Node exports the same cut surfaces as the browser.

```
python still.py rotor --width 2400 --spp 4 --batches 6 --scene index.html --out images
python still.py gap --width 2400 --spp 2 --batches 5 --scene index.html --out images
```

## Revised disc

The final rotor view uses a radial texture coordinate and different highlight widths along and across the circular grain on the disc. The lamp and mesh remain the same. Run the rotor command with six batches instead of four for this edition. At 760 pixels a fresh visual agent distinguished the render from the NASA photograph. The hub and ring looked metallic to that judge, who still saw slight speckling on the left blade tips. That finding fails the visual test.

A second agent independently compared the revised disc with the same photograph. That judge saw metal and a smooth rim, a flat upper cut face and the same speckle. Examining the closing triangles explained why another round of samples had failed. Some outer triangles faced inward. The mesh used a diagonal from the root even where the section had twisted at the tip. The new display closes each end across its own local thickness and keeps the cut normal separate from the blade. This leaves the section samples used for STEP unchanged.

## Final comparison

The first mesh passed a volume test even though 425 of the 7,992 triangles closing the blades and vanes pointed the wrong way or collapsed in radial projection. The new check in meshcheck.py found zero after the change. A further render still showed grain on one exposed face. The final renderer uses the variance across the six batches to smooth noisy samples with similar surface normals after denoising. It can soften small highlights. Some grain remains along the narrow side at full resolution. The full-width still uses the revised display mesh with SHA-256 9bf8740ba0eb074fe7ddeb0082e6efb0bea8bd9dccdc51e84206eca476ea88ed as exported at zero magnification. The gap portrait predates this correction, which is outside its framing.

Two fresh agent judges compared this last image with the NASA Glenn photograph at 760 pixels. Both identified the render from its uniform finish. Neither flagged jagged edges, speckle or clay-like metal at that scale. One found the hub too smooth. The other recognized the fine rings on the bore as a metallic finish. These verdicts apply to the comparison size only. The earlier misses stand.
