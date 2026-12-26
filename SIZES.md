# Sizes and settings

Copied from `source/layout.json` and `source/stage.json`, which the programs read. To change a size, change it there.

**Engine** means it comes from the [Engine Teams engine](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c). **Guess** means it was chosen for this study; no drawing or measurement stands behind it.

## The turbine

| Size | Value | From | Name in the file |
|---|---:|---|---|
| Blades on the wheel | 43 | Engine | `blade_count` |
| Still vanes in front of it | 31 | Engine | `vane_count` |
| Radius at the middle of the blades | 105 mm | Engine | `radius` |
| Blade height (radius 88 to 122 mm) | 34 mm | Engine | `blade_height` |
| Speed | 27,000 turns a minute | Engine | `rpm` |
| Radius at the tips of the seal teeth | 126 mm | Guess | `seal_radius` |
| Seal teeth | 3 | Guess | `fin_count` |
| Gap between teeth and ring while running | 0.24 mm | Guess | `datum_gap` |
| The hair: the change of gap that is priced | 0.08 mm | Chosen | `hair` |
| Radius of the hole for the shaft | 23 mm | Guess | `shaft_r` |
| Wheel, along the shaft | −11 to 11 mm | Guess | `rotor` |
| Vanes, along the shaft | −35 to −14 mm | Guess | `vane` |
| Band round the blade tips, radius | 122 to 124 mm | Guess, set to the engine's blade tip | `shroud` |
| Height of a seal tooth | 2 mm | Guess | `fin_height` |
| Distance from tooth to tooth | 6 mm | Guess | `fin_pitch` |
| Width of a tooth at its tip | 0.25 mm | Guess | `fin_crest` |
| Worn edge of a tooth, radius | 0.05 mm | Guess | `fin_edge_worn` |
| Outer ring, radius (the gap is added to both) | 126 to 135 mm | Guess | `housing_plus_gap` |

The outlines of blade, vane, disc and hub are guesses too. They are formulas in `source/stage.js`: each blade and vane has 56 points on each of 17 rings from hub to tip.

## The engine round it

| Setting | Value | From | Name in the file |
|---|---:|---|---|
| Pressure in the main chamber | 230 bar | Engine | `pc` |
| Pressure after both turbines | 253 bar | Engine | `pout` |
| Oxygen to methane, by weight | 3.6 | Engine | `of` |
| Oxygen and methane together | 485 kg/s | Engine | `mass` |
| Temperature of the methane-rich fire | 875 K | Engine | `fuel_fire` |
| Pressure ratio of the oxygen turbine | 1.75 | Guess | `ratio` |
| Spare shaft power | 10 % | Guess | `reserve` |
| Oxygen and methane as they arrive | 90 K and 111 K | Guess | `oxygen_K`, `methane_K` |
| Pressure as they arrive | 8 bar | Guess | `inlet` |
| Pressure after an added booster pump | 20 bar | Guess | `boost` |
| Efficiency of that booster | 45 % | Guess | `boost_eta` |
| Efficiency of turbine and main pump, each | 78 % | Guess | `turb_eta`, `pump_eta` |
| Gas that slips past the wheel | 1.5 % | Guess | `bypass` |
| Pump pressure over fire pressure | 1.12 | Guess | `burner_factor` |

## What the turbine takes in and gives out

Calculated for the redrawn throat at pressure ratio 1.75, from `source/ports.json`.

| | Value |
|---|---:|
| Oxygen-rich gas | 363.0 kg/s |
| Going in | 442.8 bar, 546.1 K |
| Coming out | 253 bar, 486.7 K |
| Shaft power, spare power included | 22.79 MW |
| Turning force on the shaft | 8,061 N·m |
