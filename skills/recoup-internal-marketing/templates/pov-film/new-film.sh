#!/usr/bin/env bash
# Start a POV film: new-film.sh <film dir>. Copies the kit, the runner and the penny film as a starting point.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; dir="$1"
[ ! -e "$dir/scene.py" ] || { echo "$dir already holds a film"; exit 1; }
mkdir -p "$dir/gen" "$dir/assets" "$dir/stills"
cp "$here/"*.py "$dir/"; cp "$here/gen/"*.mjs "$dir/gen/"; cp "$here/assets/"* "$dir/assets/"
echo "ready: write $dir/CONCEPT.md, then edit perf.py (times, TITLE, TITLE_END, lids), scene.py (the sets) and audio.py (the cues)"
