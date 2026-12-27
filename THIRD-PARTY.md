# What is not ours

The licences of this repository cover what was made in this work. They don't cover what is listed here.

## The engine by Engine Teams

The [full-flow engine by Engine Teams](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c) is the starting point: its operating point, its numbers of blades and vanes, and the engine drawn round the turbine. Engine Teams opened it on 27 December 2026 under `MIT OR Apache-2.0`, the same licences as here: [engine-full-flow](https://github.com/tangle-discovery/engine-full-flow) holds its programs, model, part table and known faults. It is contained or visible in:

- `page/index.html`, which is their page adapted, and `film/film.mp4`
- `pictures/page-engine.png` and `pictures/page-taken-apart.png`
- `source/motion.json`, `source/front.webp` and `source/front_mobile.webp`
- `earlier/first-study.html` and `earlier/first-study.png`

What was kept and what was changed is written in [source/lineage.md](source/lineage.md), and again inside `page/index.html` under "The first engine". Both were written before publication. They call the study private and say that no public release of the parent's assets is implied. The study is public now, and we left those words as they were. What they say about rights was overtaken on 27 December 2026, when Engine Teams opened the engine.

## Programs

- **Three.js**, revision 170, is inside `page/index.html` and `earlier/first-study.html`. MIT, see [licenses/three.js-LICENSE.txt](licenses/three.js-LICENSE.txt).
- **MULTALL 20.9** by John Denton calculated the stage. The program is not here; `source/stage/stage.py` fetches it from [its author](https://sites.google.com/view/multall-turbomachinery-design). `solver-output/` holds what it printed.
- **OpenFOAM 1912** calculated the seal. Not here; `source/seal/run.py` fetches it from Debian and changes one equation as it builds. GPL-3.0. [openfoam.com](https://www.openfoam.com/)
- Installed by you, under their own licences: [CoolProp](https://coolprop.org/), [Cantera](https://cantera.org/), NumPy, SciPy, pandas, mistune, Open CASCADE through cadquery-ocp, and for the pictures Mitsuba 3 and Intel Open Image Denoise.

No typeface is included.

## Published sources

Only numbers, formulas and links were taken from these. No paper or figure is copied here. Values read off a chart are marked as such, with the reading error, in `source/blind/` and `source/second/`.

| Used for | Source |
|---|---|
| First forecast, seal | Stocker, Cox and Holle, NASA, [19780019484](https://ntrs.nasa.gov/citations/19780019484) |
| First forecast, turbine | Szanca, Schum and Hotz, NASA, [19740008589](https://ntrs.nasa.gov/citations/19740008589) |
| First forecast, water in oxygen | Neichel and Franck, [KIT 270034123](https://publikationen.bibliothek.kit.edu/270034123) |
| Second forecast, turbine | Kofskey, Roelke and Haas, NASA TN D-7625, [19740018139](https://ntrs.nasa.gov/citations/19740018139) |
| Second forecast, seal | Facchini, Innocenti and Micio, [ETC9 paper 268](https://torroja.dmt.upm.es/congresos/etc9_2011/pdf/papers/2011-ETC_9-Paper_268-COLOR.pdf) |
| Efficiency lost to a gap | Haas and Kofskey, NASA TP 1032, [19770025138](https://ntrs.nasa.gov/citations/19770025138) |
| Leak through a toothed seal | [Applied Sciences 13, 6863](https://www.mdpi.com/2076-3417/13/12/6863) |
| Roughness | Bellucci and others, [Politecnico di Milano](https://re.public.polimi.it/handle/11311/977949) |
| Birth of water drops | Kim and others, [NIST](https://www.ncnr.nist.gov/programs/sans/pdf/publications/0326.pdf) |
| Fog in a steam nozzle | Azzini and Pini, [doi 10.1088/1742-6596/821/1/012008](https://doi.org/10.1088/1742-6596/821/1/012008) |
| Growth of drops | [Energies 10, 2033](https://www.mdpi.com/1996-1073/10/12/2033) |
| Work lost to fog | Petr and Kolovratnik, [ETC 2011-037](https://www.euroturbo.eu/paper/ETC2011-037.pdf) |
| Water and ice | IAPWS, [surface tension](https://iapws.org/technical-guidance/release/Surf-H2O), [melting](https://iapws.org/technical-guidance/release/MeltSub) |
| A turbine to check the power sum | [RD-170 figures](https://www.lpre.de/energomash/RD-170/index.htm) |
| Strength of the metal, safety factors | NASA [19660014569](https://ntrs.nasa.gov/citations/19660014569), [NASA-STD-5012](https://standards.nasa.gov/standard/nasa/nasa-std-5012) |
| Heat growth of the metal | Special Metals, [Monel K-500](https://www.specialmetals.com/documents/technical-bulletins/monel-alloy-k-500.pdf) |
| Metal in hot oxygen | NASA [19930011022](https://ntrs.nasa.gov/citations/19930011022), [19890004885](https://ntrs.nasa.gov/citations/19890004885) |

More on earlier work: [source/prior.md](source/prior.md).
