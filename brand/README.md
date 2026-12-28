# Charly's drawings and the logo

The flat side of the brand. `opencharly/docs` shows copies of some of these files; this folder is where they are made.

| Path | What it is |
|---|---|
| `drawings/<name>.svg` | 67 drawings: 40 poses of the whole Charly, `hero` (the large one), `head`, 16 expressions (`mood-…`), 8 hive icons (`hive-…`), and the logo, `wordmark` |
| `icons/` | four favicons and `social.png`, the card shown with a shared link |
| `sheets/` | the supplied originals, used or not. Never edit them |
| `crops.json` | every drawing: its sheet, its place on it, and what is drawn anew because the sheet has it wrong |

## Use a drawing

- Each figure has a cream edge, so that its dark outline stays visible on a dark page.
- The logo takes the text colour around it when the SVG stands in the page itself. In an `<img>` it is black.
- Charly looks the same everywhere: open eyes with large pupils, drawn as soft ovals; a dark outline; two wings that are nearly
  hexagons. Never round the wings off or make them regular. Only the `mood-…` drawings show another face.
- Colours: honey `#FDB515`, cream `#F9EBD7`, dark `#2A2627`, page cream `#FFF9F0`.
- The two hive icon sheets also show logos of other projects. Use only the eight `hive-…` drawings.

## Change a drawing

Edit `crops.json` or `source/trace-brand.py`, never an SVG: the next run writes it again. From the root of the repository:

```bash
python3 -m venv /tmp/v && /tmp/v/bin/pip install vtracer==1.1.0 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0
npm ci

/tmp/v/bin/python source/trace-brand.py [name ...]     # writes drawings/, all of them in about 2 minutes
node source/check-brand.mjs                            # compares every drawing with its sheet
node source/build-brand.mjs                            # writes icons/; needs the font JetBrains Mono installed
```

After a new face or head, rebuild the 3D model too: it takes its face from `drawings/head.svg`. See
[`character/README.md`](../character/README.md).

When the change has landed, run `node scripts/sync-brand.mjs` in `opencharly/docs` to update the copies there.
