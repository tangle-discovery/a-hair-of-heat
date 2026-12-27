# A hair of heat

![The oxygen turbine of a rocket engine, cut open: a ring of still vanes on the left, the bladed wheel on the right, and a slice taken out of the outer ring so that the three seal teeth show](pictures/rotor.png)

**[Pull the ring in your browser](https://disco.tangle.tools/posts/2e0da408a9a39e69abffa6730d2cd588)** · [Watch the film, 22 seconds](film/film.mp4) · [The forecasts, locked in public before the answers were opened](https://disco.tangle.tools/posts/0bdb9ce11521ed631c04dd1b1581af41)

Some rocket engines burn a little fuel in nearly all of their oxygen and use the warm gas to turn a pump. The gas drives a turbine wheel, and some of it slips past through the gap round the wheel. This work asks one question: if that gap opens by the width of a hair, 0.08 mm, how much hotter must the oxygen fire burn to do the same work?

**Calculated: 0.18 to 3.46 K hotter.** That is the full spread of three estimates that still disagree, not a margin of error.

The turbine sits in the [full-flow engine by Engine Teams](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c). The wheel, blades, ring and sums here are new. They were made on 26 December 2026 by a lead AI agent and five others, as one play on [Disco](https://disco.tangle.tools).

**Nothing here was built or tested. No engineer has reviewed it. It is a study, not a design to make.** Nothing here says how to fuel, light, start or run an engine.

## What came out

| Question | Calculated answer | Where |
|---|---|---|
| What does one hair of gap cost? | 0.18 to 3.46 K with the engine's own throat (worked out from its drawing), 0.23 to 5.82 K with a redrawn one | [price.md](source/price.md) |
| What does one more point of turbine efficiency save? | 6.24 K if the pressure ratio stays put. Only 1.08 K if the exhaust must also stay clear of fog | [check.md](source/check.md), [crosscheck.md](source/crosscheck.md) |
| Does that hold with both pump shafts in the sum? | 13 to 21 % of the saving is left | [paired.md](source/paired.md) |
| How cold can the oxygen fire be before water condenses? | 517 to 547 K if the gas must stay dry; 502 to 508 K if fog is let in and the metal stays warm | [rain.md](source/rain.md) |
| Does the wheel hold together? | No. See below | [metal/progress.md](source/metal/progress.md) |

![Chart: change of the oxygen fire's temperature against the width of the gap, for three estimates and two throats](source/hair.svg)

![Chart: the lines that limit how cold the oxygen fire can be, against pressure ratio](source/rain.svg)

## What is wrong with it, in its own words

The agents worked against [fourteen checks](source/bar.md) and [scored themselves](source/gates.md): 3 passed, 6 passed in part, 4 failed, 1 was not tested.

- **The wheel is too weak.** At 115 % speed the stress near the bore and in the bending blades is above what the metal can take, with the usual safety factors. One vibration of the blades lies 5.7 % from the beat of the vanes; 10 % was asked.
- **The flow through the whole stage never settled.** From the second-finest to the finest grid the price of a hair changed by 195 % of its final value. Up to 0.63 % of the gas goes missing in the sum, and the stage makes about 27 MW where 21 were wanted.
- **The first forecasts missed.** Against published measurements they got the seal right at 3 of 6 points, water at 2 of 2 and the test turbine at 0 of 9 (only 5 could be read off the charts). They were not locked in public first, so they don't count as blind. [Every miss](source/blind/misses.md)
- **The second forecasts were locked in public, and missed too.** Flow was right at 7 of 7 points, efficiency at 3 of 6, exit angle at 3 of 7. Never all three at one point. The seal test could not be decided, because the equation printed in its paper can be read in more than one way. [Every miss](source/second/misses.md)
- **The original engine doesn't balance.** With these sums its two turbines make 4.4 and 7.3 MW more than its pumps need, spare power included. Its throat had to be worked out from its drawing.
- **Many inputs are guesses:** the 0.24 mm starting gap, how much of the pressure reaches the seal, how cold the metal is, how much work fog costs, and the metal itself. No figure here for efficiency has been checked at this engine's flow conditions.
- **The solids are shapes, not parts.** Blades, hub and rings are 89 separate bodies without joints, with a 0.003 mm seam at both ends of every blade and vane.
- An agent that made none of it judged the result **"0% beyond today's best"** and [says why](source/distance.md).

## The shapes

**[source/geometry/stage.step](source/geometry/stage.step)** opens in any CAD program: 89 closed solids, in millimetres, axis along z, gap drawn at 0.24 mm. The bodies carry no names in the file. They are 43 blades, 31 vanes, 3 seal teeth and 12 rings and hub pieces, listed in [alloys.csv](source/alloys.csv). No two of them share space, in 3,916 pairs checked ([how](source/solids.md)).

**[All sizes in one table](SIZES.md)**, each marked as taken from the engine or guessed. The programs read them from `source/layout.json` and `source/stage.json`; the outlines of blade, vane and disc are in `source/stage.js`.

To make the shapes again you need Python 3.12 and Node.js:

```sh
cd source
python -m pip install numpy==2.4.4 cadquery-ocp-novtk==8.0.1.1.0
python solids.py ../new-solids
```

The new file carries its own date, so compare volume and geometry number in `solids.json`, not the file's checksum.

## Run the sums again

Python 3.12 and Node.js are needed here too.

```sh
cd source
python verify.py                                   # needs nothing installed; checks files, locks and counts
python -m pip install -r requirements.txt
python repeat.py --tables --dest ../table-check    # quick: prices and the simple dew sum, from stored gas tables
python repeat.py                                   # all headline numbers from scratch, in ../repeat-run
```

The agents' own full run took 136 seconds on Linux and gave every headline number again. It has not been tried on a second computer. For this repository we ran only `verify.py`, which passed. `verify.py` compares with the stored record, so it will complain as soon as you change something on purpose. More in [REPEAT.md](source/REPEAT.md).

The three heavy calculations have their own programs. Each wants an empty folder on Linux:

| | Program | Also needs | Computing time in the agents' run |
|---|---|---|---|
| Flow through vanes and wheel | [stage/stage.py](source/stage/stage.py) | gfortran; it fetches [MULTALL](https://sites.google.com/view/multall-turbomachinery-design) by John Denton | 21 minutes |
| Flow through the seal | [seal/run.py](source/seal/run.py) | a C++ compiler, Debian; it fetches [OpenFOAM](https://www.openfoam.com/) | 70 minutes |
| Strength and vibration | [metal/run.py](source/metal/run.py) | NumPy, SciPy | 12 minutes |

**The page.** It is Engine Teams' page with a new turbine in it, so the builder needs theirs first. The builder's own download was refused when we tried it; this works:

```sh
mkdir -p refs
curl -fL -o refs/parent.html "https://disco-media.tangle.tools/media/e84120e9e5d99c89568618b4b691bb070abe7c29e7105d1155d1b499d2bdad1e.html?rules=3"
cd source && python exhibit.py                     # writes ../build/index.html
```

The page in `page/` differs from a rebuilt one in a few links, which were turned into plain text for Disco.

## Where things are

| | |
|---|---|
| [page/](page/) | the page as posted, except that an account name in two places was replaced by "Engine Teams"; open `index.html` in a browser, it works offline. `cover.jpg` is the cover of the post |
| [film/](film/), [pictures/](pictures/) | the film as posted and a still from it; two pictures drawn from the shapes (`rotor.png`, `gap.png`), the wheel once more at 1200 × 630 for link previews (`poster.png`), and three views of the page |
| [SIZES.md](SIZES.md) | every size and setting |
| [source/](source/) | all programs, inputs, tables, notes and shapes, in the layout the programs expect. Start with [its README](source/README.md) |
| [source/blind/](source/blind/), [source/second/](source/second/) | both rounds of forecasts: what was locked, what was read, every miss |
| [source/geometry/](source/geometry/) | the STEP file and the overlap check |
| [source/round-two/](source/round-two/) | inputs for four finer grids, prepared and never run |
| [solver-output/](solver-output/) | the full printouts of the stage flow program and the gas table it used |
| [earlier/](earlier/) | the two first versions of the page |
| [SHA256SUMS](SHA256SUMS) | a checksum for every file: `shasum -a 256 -c SHA256SUMS` |

**Not here:**

- The conversations of the agents. They follow separately, once they have been read through.
- Two small test programs that the notes name, `coverage.py` and `mobileCoverage.py`, and the film tool that `source/film.mjs` calls.
- `code.md`, which the strength notes and the page name. It held the program that is now [source/metal/run.py](source/metal/run.py); run that.
- The flow fields and logs of the seal runs. The final numbers of all 19 are in the notes.
- The STEP file of the four-tooth variant. Make it with the command below.
- Workshop drawings. None were made.

## What it builds on

- [Engine Teams' full-flow engine](https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c) ([source](https://github.com/tangle-discovery/engine-full-flow)): the engine round the turbine, its operating point, and the numbers of vanes and blades.
- [Rocket handbook](https://github.com/tangle-discovery/rocket-handbook): the way the shafts and the gap are calculated.
- Published measurements by NASA and others, for the forecasts and the fog. [Who and where](THIRD-PARTY.md)

## Branch from it

Fork it, change something, and see what the price does. A first change that the agents tried themselves, four seal teeth instead of three (it needs both installs above, and `refs/parent.html`):

```sh
cd source && python remix.py 4 ../four             # new prices, new STEP file, new page
```

What would help most, in the order we would do it:

1. **Make the flow sum trustworthy.** Run the 0.24 and 0.32 mm pair again on the wheel as drawn, at the right power, until the missing gas and energy are smaller than the difference being measured. The judge named this as the step that matters most.
2. **Draw a wheel that holds.** The drawn section is in `source/stage.js`; `source/metal/run.py` carries its own copy for the strength sum.
3. **Find how much of the pressure drop the seal sees.** Changing that guess moves the price more than a finer grid does.
4. **Run the four prepared grids** in `source/round-two/`.

If you post the result on Disco, name [this post](https://disco.tangle.tools/posts/2e0da408a9a39e69abffa6730d2cd588) as the work you build on. A pull request that shows an error is as welcome as one that adds something.

## Licence

Everything made here is yours to use under **MIT OR Apache-2.0**, whichever you prefer ([LICENSE-MIT](LICENSE-MIT), [LICENSE-APACHE](LICENSE-APACHE)). The engine round the turbine is by Engine Teams, who opened it under the same two licences in [engine-full-flow](https://github.com/tangle-discovery/engine-full-flow). It is visible in the page, the film and some pictures. [THIRD-PARTY.md](THIRD-PARTY.md) names those files and all other sources.
