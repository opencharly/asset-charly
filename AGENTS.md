# AGENTS.md — opencharly/asset-charly

The home of everything that shows Charly the bee: the logo, the flat drawings, the 3D model and the film sets. `README.md` is the overview for people; this file is what an agent needs
to use the assets without looking inside them, and to change them without losing work.

## Pick the right file

| You want | Take |
|---|---|
| the logo | `brand/drawings/wordmark.svg`; favicons and the social card are in `brand/icons/` |
| a drawing of Charly on a page | `brand/drawings/<name>.svg`; `mood-<name>` for expressions, `hive-<name>` for the area hives |
| the same as a bitmap, in the 3D look | `character/poses/<name>.png` (transparent, cream edge) |
| Charly moving on a web page | `character/charly.glb`, one animation per pose, named like the pictures |
| a backdrop for explaining a hive | `rooms/charly-rooms.glb`, or `rooms/charly-rooms.blend` |
| the meadow, the tree, the place under the tree | `meadow/meadow.glb`, or `meadow/charly-meadow.blend` |
| one building alone | `hives/charly-hives.glb`, object `hive-<name>` |
| where things stand | `meadow/map.png` for people, `source/plots.json` for scripts |

## Facts to rely on

- **Units.** glTF axes: Y is up, Charly faces +Z and is about 2.4 units tall. A room is about 13 units wide and 9 deep, and open
  towards +Z. Blender's importer turns the axes; in a `.blend` file Z is up and the front is -Y.
- **Look.** Unlit flat colours with ink outlines. Light and shade are painted into the models: add no lights and no shadows, and
  use no tone mapping (Blender: view transform *Standard*).
- **Time.** Twelve pictures a second, held, never blended. `meadow.glb` has one animation, `world`; `charly-rooms.glb` has one,
  `rooms`. Both loop after 8 seconds.
- **`R` and `L`** in bone names are Charly's own right and left.
- **Rooms** share one file, 44 units apart. To show one, hide every top-level object whose name does not end in `-<hive>`. Match the
  whole ending: `-pod` and `-podman` are two hives.

## Names

| Name | In | What it is |
|---|---|---|
| `Spot-<mark>` | `meadow.glb` | an empty where Charly can stand: `home`, `door`, `path`, `flowers`, `swing`, `station`, `hive-<hive>` |
| `Spot-in-<hive>` | `charly-rooms.glb` | the same inside a room |
| `Place-01` to `Place-80` | `meadow.glb` | every building site, built or free, with position, turn and scale |
| `Hive<nn>-<hive>` | `meadow.glb` | a building on the meadow |
| `Room-<hive>`, `Screens-<hive>` | `charly-rooms.glb` | the room, and what glows in it |
| `SignBoard-<hive>` | `charly-rooms.glb` | the board with a line of charly; hide or replace it |
| `Room <hive>` | `charly-rooms.blend` | the collection with all of that room |
| `CharlyRig`, `CharlyFace` | each `.blend` | the skeleton, and the mesh that carries the face's shape keys |

`meadow/shots.json` and `rooms/rooms.json` hold `spots` (positions), `views` (a good camera for each mark, relative to it) and `shots`
(camera path, target, lens, Charly's mark, turn and animation), in glTF axes.

## Use a room or a hive from a script

```python
import bpy
from pathlib import Path
repo = Path('/path/to/asset-charly')

# one room, copied out of the film file
with bpy.data.libraries.load(str(repo/'rooms/charly-rooms.blend')) as (there, here):
    here.collections = ['Room fedora']
bpy.context.scene.collection.children.link(here.collections[0])
bpy.data.objects['SignBoard-fedora'].hide_render = True          # without its board

# one hive, set down on free site 7 of the meadow
bpy.ops.import_scene.gltf(filepath=str(repo/'hives/charly-hives.glb'))
bpy.ops.import_scene.gltf(filepath=str(repo/'meadow/meadow.glb'))
for o in [o for o in bpy.data.objects if o.name.startswith('hive-') and o.name != 'hive-rhel']:
    bpy.data.objects.remove(o)                                    # the file holds every building
bpy.data.objects['hive-rhel'].matrix_world = bpy.data.objects['Place-07'].matrix_world
```

For three.js, use the example in `README.md`.

## What is written by hand, and what is not

| By hand | Written by |
|---|---|
| `source/`, `brand/crops.json`, `character/viewer.html`, the Markdown files | — |
| `brand/sheets/`: the supplied originals; on four, the figures with a logo of another project were taken out. Do not edit them | — |
| `brand/drawings/` | `source/trace-brand.py` |
| `brand/icons/` | `source/build-brand.mjs` |
| `character/charly.glb`, `charly.blend`, `poses/` | Charly's own scripts, see `character/README.md` |
| `meadow/`, `rooms/`, `hives/`, `viewer/index.html` | `source/build.sh` |
| `character/stills/`, `character/all-poses.png`, `meadow/monument.jpg`, `rooms/interiors.jpg`, `hives/hives.jpg` | screenshots; no script makes them |

Never edit a generated file. Change its source, rebuild, and commit both together. When you change `charly.glb`, rebuild the
`blend` step too, because both films contain Charly. When the look changes, take the screenshots again: from the
viewer for the meadow and the rooms, from `character/viewer.html` for Charly.

## Keep to these

- **One home.** A Charly file lives here. `opencharly/docs` holds copies of what its site shows; after a change here has landed,
  update them in its `public/brand/`.
- **Nothing copyrighted.** No logo, mascot, brand picture or lettering of another project, and none redrawn. Nod to a project through
  its colours or its theme.
- **Every building is one of a kind** in shape, pattern and colours. A new hive is a new design, not a recoloured old one.
- **It is a meadow with beehives.** Leave room between the hives. A free site is plain meadow; only the map shows it.
- **The tree is the home of the Charly hive.** It gets no building of its own.
- **A grown-up look:** muted colours, painted light, working architecture. Not a toy world.
- **Charly's head, face and nearly hexagonal wings** are what makes this Charly. They change only when the brand's drawings do.
- **What a room shows must be true.** Its exhibit and its board follow the charly documentation. Check a command there before it goes on a
  board, and update versions such as `fedora:43` when the base images move.

## Check your change

`source/build.sh meadow` ends with its own checks. Expect `0 blocked`, `0 collisions`, and empty lists for overlapping houses, houses in
the street and touching buildings. The last line also lists plots whose front garden meets a path; that is expected.

`source/build.sh blend` must end in `0 wrong` twice. For Charly, `python3 source/check-charly-3d.py` must report `findings: 0`.
For the drawings and the icons, `node source/check-brand.mjs` must print no `FAIL`. The checks prove themselves with
`--self-test`: `check-brand.mjs`, `trace-brand.py` and `check-charly-3d.py`.

The same source gives the same `.glb` files, `map.png` and `.json` files byte for byte, with the versions in `source/requirements.txt`.
The `.blend` files differ after every build, even without a change, so commit them only when their content changed. Then look at the
result in `viewer/index.html`: the checks do not judge beauty.

## Landing

PR-only: the org's validator checks every pull request and merges it when it passes. The rulebook is the umbrella `AGENTS.md` in
`opencharly/opencharly`; its rules are not repeated here.
