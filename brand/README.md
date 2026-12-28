# Charly's drawings and the logo

The flat side of the brand. `opencharly/docs` shows copies of some of these files; this folder is where they are made.

| Path | What it is |
|---|---|
| `drawings/<name>.svg` | one file each: poses of the whole Charly, `hero` (the large one), `head`, expressions (`mood-…`), hive icons (`hive-…`), and the logo, `wordmark` |
| `icons/` | four favicons and `social.png`, the card shown with a shared link |
| `sheets/` | the supplied originals, used or not. Never edit them |
| `crops.json` | every drawing: its sheet, its place on it, and what is drawn anew because the sheet has it wrong |

## Use a drawing

- Each figure has a cream edge, so that its dark outline stays visible on a dark page.
- The logo takes the text colour around it when the SVG stands in the page itself. In an `<img>` it is black.
- Charly looks the same everywhere: open eyes with large pupils, drawn as soft ovals; a dark outline; two wings that are nearly
  hexagons. Never round the wings off or make them regular. Only the `mood-…` drawings show another face.
- Colours: honey `#FDB515`, cream `#F9EBD7`, dark `#2A2627`, page cream `#FFF9F0`.
- The two hive icon sheets also show logos of other projects. Use only the `hive-…` drawings.

## Change a drawing

Never edit an SVG: the next run writes it again. What to edit instead:

- **One drawing:** its line in `crops.json`. `"face": ["calm", 79.5, 77.5, 119, 66.5]` takes the sheet's face out and draws the
  face `calm` in its place. The four numbers are where the lids begin and end, x and y, in pixels of the crop. The faces to choose
  from are in `FACES` in `source/trace-brand.py`. Without `face`, the sheet's own face stays: do that only where
  it already looks like the others.
- **The face itself:** `BROWS`, `OPEN`, `NOSE` and `SMILE` in `source/trace-brand.py`. That changes every drawing with a `face`.

From the root of the repository:

```bash
python3 -m venv /tmp/v && /tmp/v/bin/pip install vtracer==1.1.0 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0
npm ci      # these versions are for the drawings only; the 3D scripts have their own in source/requirements.txt

/tmp/v/bin/python source/trace-brand.py [name ...]     # writes drawings/, all of them in about 2 minutes
node source/check-brand.mjs                            # compares every drawing with its sheet
node source/build-brand.mjs                            # writes icons/ from head, hero and wordmark; needs the font JetBrains Mono installed
```

When `drawings/head.svg` changed, rebuild the 3D model too, because it takes its face from there. See
[`character/README.md`](../character/README.md).

When the change has landed, run `node scripts/sync-brand.mjs` in `opencharly/docs` to update the copies there. For a drawing the site does not have yet, add
its name: `node scripts/sync-brand.mjs wave`.
