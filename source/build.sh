#!/usr/bin/env bash
# Rebuilds the film sets from their source and puts the results where they belong.
#   source/build.sh [meadow|rooms|hives|map|blend|viewer ...]      (no argument: everything, about 10 minutes)
# Works in build/, which git ignores. The steps after "meadow" use what the last build, or the repository, holds.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"; b="$root/build"; charly="$root/source/build-charly-3d.py"
mkdir -p "$b"; cp "$root"/source/*.{py,mjs,html,json,ttf} "$b"/; cd "$b"
[ -f meadow.glb ] || cp "$root/meadow/meadow.glb" .
[ -f shots.json ] || cp "$root/meadow/shots.json" .
[ -f charly-rooms.glb ] || cp "$root/rooms/charly-rooms.glb" .
[ -f rooms.json ] || cp "$root/rooms/rooms.json" .
[ -f charly-hives.glb ] || cp "$root/hives/charly-hives.glb" .
steps=("$@"); [ $# -gt 0 ] || steps=(meadow rooms hives map blend viewer)
for s in "${steps[@]}"; do
  echo "== $s"
  case "$s" in
    meadow) python3 build_meadow.py "$charly"; python3 shots.py "$charly"; python3 bees.py "$charly"; cp meadow.glb shots.json "$root/meadow/" ;;
    rooms) python3 build_rooms.py "$charly" charly-rooms.glb; cp charly-rooms.glb rooms.json "$root/rooms/" ;;
    hives) python3 build_hives.py "$charly" charly-hives.glb; cp charly-hives.glb "$root/hives/" ;;
    map) node sprites.mjs sp.json; python3 build_map.py "$charly" map.png; cp map.png "$root/meadow/" ;;
    blend) python3 build_blend.py "$root/character/charly.blend"; python3 build_blend.py "$root/character/charly.blend" rooms; cp charly-meadow.blend "$root/meadow/"; cp charly-rooms.blend "$root/rooms/" ;;
    viewer) python3 build_viewer.py "$root/viewer/index.html" ;;
    *) echo "unknown step: $s" >&2; exit 2 ;;
  esac
done
