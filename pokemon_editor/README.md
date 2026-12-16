# PokéEditor

A local, browser-based editor for Pokémon in a
[`pokeemerald`](https://github.com/pret/pokeemerald) decompilation checkout.
It can add or edit a Pokémon, link sprite files, change every field of the
species data, and put the Pokémon into wild encounter lists and trainer
parties.

No third-party packages are needed: the backend is Python 3 (standard library
only) and the frontend is plain HTML/CSS/JavaScript.

## Requirements

- Python 3.10 or newer
- A pokeemerald checkout (defaults to `../pokeemerald-master`)
- For building: `make`, a host C compiler, ARM binutils, libpng headers, git
  and agbcc
- For testing: mGBA (`mgba-qt`, `mgba` or `mgba-sdl`)

The editor itself is pure Python and works on any Linux distribution (and on
macOS/Windows). `run.py` checks the build/emulation dependencies at startup;
when something is missing it prints the platform-specific install command and
can install it for you:

```bash
python3 run.py --check-deps      # report only, exit 0/1
python3 run.py --install-deps    # install missing packages + agbcc
```

Installation uses the native package manager (`apt`, `dnf`, `pacman`,
`zypper`, `apk`, `xbps-install`, `emerge` or `eopkg`) with `sudo`, and clones
and builds agbcc from https://github.com/pret/agbcc into the project when
needed. In interactive terminals the launcher asks before installing; pass
`--install-deps` to skip the question or `--skip-deps` to skip the check.

It runs on Linux, macOS and Windows; package auto-installation is Linux-only.

## Run

```bash
cd pokemon_editor
python3 run.py --project ../pokeemerald-master --open
# or: python3 -m pokemon_editor --project ../pokeemerald-master --port 8000
```

Then open <http://127.0.0.1:8000/>. Use `--host 0.0.0.0` if you want to reach
the editor from another device on your network (there is no authentication;
only do this on a trusted network).

## What you can do

### Toolbar
- **＋ New Move / ＋ New Item** open the same rich creation dialogs as the
  in-editor ＋ buttons, from anywhere.
- **Compile** menu: choose MODERN build / clean build / job count, then build
  a full `.gba` ROM or a `.bps` patch, or launch the ROM in mGBA.
- A `.bps` patch is diffed against a base ROM that you provide once; it is
  remembered in `.pokemon_editor_baseline.gba` inside the project.

### Pokémon tab
- Browse/search every species.
- Edit all species fields: base stats, types, abilities, items, catch rate,
  exp yield, EV yields, gender ratio, egg cycles, friendship, growth rate, egg
  groups, safari flee rate, body colour and no-flip.
- Edit the display name, National/Hoenn Dex mapping and cry id.
- Replace the front, animated front, back, icon and footprint PNGs and the
  normal/shiny palettes, or copy the whole sprite set from another species.
- Edit **evolutions** (method, level/item parameter, target species) in up to
  five slots per Pokémon.
- Edit the **move pool**: level-up moves (forks a shared learnset
  automatically), TM/HM compatibility, tutor moves and egg moves.
- **Add** a Pokémon: it is inserted before `SPECIES_EGG`, cloned from a
  template species (data, learnsets, TMs/tutors, cry, animations, sprites),
  and then fully editable.
- Every dropdown has a **＋** button that creates a new entry with its
  related engine data (type, ability, item, move, growth rate, egg group,
  body colour, National Dex entry, Hoenn Dex entry).
- The **move creator** edits every `BattleMove` field (effect, power, type,
  accuracy, PP, secondary chance, target, priority, flags), contest
  effect/category, description and animation; it can also create a **TM**
  for the move (new TM item, TM list entry, icon, bag data) and add the
  move to the **tutor list**.
- The **item creator** clones a template item and exposes its name,
  description, price, bag pocket, use type, hold effect, battle usage and
  function fields; its icon and held-item effect are carried over too.

### Encounters tab
- Pick an encounter group and map.
- Change the species and level range of any slot, change the encounter rate,
  or add a species to a free/replaced slot.

### Trainers tab
- Search trainers and edit their metadata (name, class, picture, music, AI
  flags, items, double battle).
- Edit every party slot (species, level, IV, held item, moves), add a Pokémon
  to a party (max 6) or remove one.

### Validate tab
1. Structural checks (constants, duplicate entries, missing graphics,
   referenced files, encounter slots, trainer parties, ...).
2. C syntax checks of the real translation units with the host `gcc`
   (14 units, including `src/pokemon.c`, `src/data.c`, battle/type/item/move
   data, party menu and daycare).
3. Optional full `make` when a toolchain is installed.
4. **Build & test**: builds the ROM and launches it in mGBA when available.

Every write is backed up first in
`<project>/.pokemon_editor_backups/<session>/` with a manifest; the Validate
tab can restore a whole session (created files and directories included).

## Adding a Pokémon: what changes

A new species gets the current `SPECIES_EGG` id and `SPECIES_EGG` (plus the
relative Unown form ids) shifts by one. The editor updates:

- `include/constants/species.h`
- `src/data/pokemon/species_info.h`
- `src/data/text/species_names.h`
- `include/graphics.h`, `src/data/graphics/pokemon.h`,
  `src/anim_mon_front_pics.c`
- `src/data/pokemon_graphics/*` tables (front, still front, back, palettes,
  footprint, animations, coordinates, elevation, unknown)
- `src/pokemon_icon.c`
- `src/pokemon.c` (dex mappings, front-animation id, animation delay)
- `src/pokemon_animation.c` (back animation)
- `src/data/pokemon/level_up_learnset_pointers.h`, TM/tutor learnsets
- `src/data/pokemon/cry_ids.h`
- new files under `graphics/pokemon/<slug>/`

## Known limitations

- A new species reuses its template's National/Hoenn Dex number (like an
  alternate form), so it shares that Pokédex entry and seen/caught flags,
  unless you create a new dex entry with the ＋ button.
- Evolutions and egg moves are not generated automatically for a new species
  (empty defaults), but they can be edited in the editor afterwards.
- New entries created from a dropdown are engine-complete but intentionally
  conservative: a new type has neutral matchups, a new ability has no battle
  effect, a new item has no field/battle effect, and a new move clones the
  template's effect and animation. Their data is fully wired into the tables
  so the ROM compiles; add bespoke behaviour in the C code.
- Trainer creation is not supported; you add Pokémon to existing trainers.
  A new trainer would also need to be placed on a map to be reachable.
- A full ROM build needs the toolchain from INSTALL.md (agbcc or
  arm-none-eabi-gcc); without it the editor validates everything it can with
  the host compiler. mGBA launching needs a built ROM and a graphical display.

## Layout

```
pokemon_editor/
├── run.py                  launcher
├── README.md
└── pokemon_editor/
    ├── __main__.py         CLI
    ├── project.py          project paths, atomic writes, backups
    ├── cparse.py           C table/struct parsing helpers
    ├── constants.py        constant headers → dropdowns
    ├── creators.py         create new constant entries + related data
    ├── species.py          species model, edit + add
    ├── moves.py            move pool + evolution editing
    ├── items.py            item data parsing
    ├── graphics.py         sprite asset validation/storage
    ├── pngtool.py          pure-Python PNG reader/writer
    ├── encounters.py       wild_encounters.json editing
    ├── trainers.py         trainers.h / trainer_parties.h editing
    ├── build.py            make, BPS patches, mGBA launch
    ├── bps.py              BPS patch encoder/decoder
    ├── validation.py       structural + gcc checks, make
    ├── server.py           HTTP server / JSON API
    └── web/                index.html, app.js, style.css

tests/
└── test_core.py            unit tests: python3 -m unittest discover -s tests -v
```
