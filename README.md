# asset-charly

The home of everything that shows Charly the bee: the logo and the flat drawings, a rigged 3D character with 52 animations, a
flower meadow with 24 hives, a room inside every hive, and the Blender films that put them together. Made for OpenCharly's
videos, pages and pictures.

![Charly beside the monument to the first server, in front of the tree](meadow/monument.jpg)

## What is here

| Folder | What it holds |
|---|---|
| [`brand/`](brand/README.md) | the logo, flat drawings of Charly, the icons, and the supplied sheets they come from |
| [`character/`](character/README.md) | Charly: `charly.glb` and `charly.blend`, a skeleton, 52 animations, props, and a still of 51 poses |
| `meadow/` | the outdoor set: `meadow.glb`, the film `charly-meadow.blend` (14 shots, 78 seconds), the map, and `shots.json` |
| `rooms/` | the inside of each of the 24 hives: `charly-rooms.glb`, the film `charly-rooms.blend` (24 shots), and `rooms.json` |
| `hives/` | every building on its own in `charly-hives.glb`, the 24 of the meadow, nine that wait for a place, and two earlier designs, `charly` and `yours` |
| `viewer/` | a page to walk around the meadow and the rooms |
| `source/` | the scripts that make all of it |

- **The map:** [`meadow/map.png`](meadow/map.png), with 24 built hives and 56 free sites
- **All interiors:** [`rooms/interiors.jpg`](rooms/interiors.jpg)
- **All poses:** `character/poses/`, one picture each. An earlier set of them is on one sheet, for a quick look:
  [`character/all-poses.png`](character/all-poses.png)

## Look around

From the root of this repository, with internet access (the viewer loads three.js from a CDN):

```bash
python3 -m http.server -b 127.0.0.1 8000
```

- <http://127.0.0.1:8000/viewer/index.html>: the meadow and the rooms. Pick a shot, an animation, and where Charly stands.
- <http://127.0.0.1:8000/character/viewer.html>: Charly alone, with the skeleton.

## Make a video in Blender

You need Blender 5.3.

1. Open `meadow/charly-meadow.blend` or `rooms/charly-rooms.blend` and save it under another name.
2. The film is already cut. Each shot has a camera, and markers on the timeline switch between them.
3. To film one hive's room, set the scene's start frame to the marker with the hive's name, and the end frame to one before
   the next marker.
4. Render. The colours are painted on, so the scene needs no lights. Leave the view transform on *Standard*.

Every room has a board with a line of charly on it. The board is an object of its own, `SignBoard-<hive>`: turn off its
rendering (the camera icon in the outliner), or put your own text in its place.

The rooms are larger than the houses, which are barely wider than Charly. Cut from the front door to the room.

To put Charly into other poses, or to make a new animation, see [`character/README.md`](character/README.md).

## Use it on a web page

This page stands in a folder of its own beside `rooms/` and `character/`, and is served over HTTP. The import map says where
three.js comes from:

```html
<script type="importmap">
{"imports": {"three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
             "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
```

```js
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

const renderer = new THREE.WebGLRenderer({antialias: true}), scene = new THREE.Scene();
renderer.setSize(innerWidth, innerHeight); document.body.append(renderer.domElement);
const camera = new THREE.PerspectiveCamera(42, innerWidth/innerHeight, .1, 600);

const load = new GLTFLoader();
const [set, charly] = await Promise.all([load.loadAsync('../rooms/charly-rooms.glb'), load.loadAsync('../character/charly.glb')]);
scene.add(set.scene, charly.scene);
for (const o of set.scene.children) o.visible = o.name.endsWith('-fedora');      // one file holds all the rooms: show this one

const mark = set.scene.getObjectByName('Spot-in-fedora');      // where Charly stands in the fedora room
charly.scene.position.copy(mark.position);
camera.position.copy(mark.position).add(new THREE.Vector3(-2.8, 2.7, 7)); camera.lookAt(mark.position.x-3, 2.2, mark.position.z-3);

const world = new THREE.AnimationMixer(set.scene); world.clipAction(set.animations[0]).play();
const actor = new THREE.AnimationMixer(charly.scene); actor.clipAction(THREE.AnimationClip.findByName(charly.animations, 'wave')).play();
charly.scene.traverse(o => { o.frustumCulled = false; });

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => { const d = clock.getDelta(); world.update(d); actor.update(d); renderer.render(scene, camera); });
```

## Change it

The scripts in `source/` write the models, the films and the map, so an edit made directly in one of those files is lost at
the next build. Python 3 and Node are needed.

```bash
pip install -r source/requirements.txt
npm ci

source/build.sh                  # everything except Charly
source/build.sh rooms viewer     # or only some of: meadow rooms hives map blend viewer
```

The map needs Chrome. If it is not at `/usr/bin/google-chrome`, set `CHROME` to its path. Charly's own scripts are
described in [`character/README.md`](character/README.md), those of the logo and the drawings in
[`brand/README.md`](brand/README.md).

**Put a hive on a free site.** Nothing else on the meadow moves.

1. Pick a number from the map. In the entry with that `no` in `source/plots.json`, change `"hive": null` to the hive's name.
2. Nine buildings are designed and waiting: `rhel`, `centos`, `rocky`, `almalinux`, `archarm`, `manjaro`, `endeavouros`, `omarchy` and
   `firecracker`. Any other hive needs its building first: a function `b_<name>` in `source/build_meadow.py`, and its colours in `PALS`.
3. Give the hive a room in `source/rooms.py`: a function like those beside it, and its line in `ROOMS`. Without a room, the build stops.
4. Run `source/build.sh`.

**Change a room or its board.** Both are in `source/rooms.py`: one function per hive, and the text of the boards in `ROOMS`
at the end. Then run `source/build.sh rooms blend viewer`.

## Rights

- The repository is under the [MIT License](LICENSE). The font in `source/` is JetBrains Mono, under the
  [SIL Open Font License](source/JetBrainsMono-OFL.txt).
- The hives are original buildings that only nod to the projects they are named after, through colour and theme. The names
  belong to those projects, and OpenCharly's use of them implies no endorsement.
- Two sheets in `brand/sheets/`, the hive icon sheets, also show logos of other projects. Those are not covered by this
  repository's licence. Do not use them.
- A red fedora is also Red Hat's trademark. Check that before you use the `fedora` hive in public.
