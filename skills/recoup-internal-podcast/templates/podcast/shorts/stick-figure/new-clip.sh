#!/usr/bin/env bash
# Set up a stick-figure short folder: new-clip.sh <clip dir> <cut audio .m4a>
# Copies the kit, render runner, contact-sheet script and fonts next to a starter beat sheet.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; dir="$1"; mix="$2"
mkdir -p "$dir/gen" "$dir/comp/assets" "$dir/qa"
cp "$here/kit.mjs" "$here/render.mjs" "$here/sheet.py" "$dir/gen/"
[ -f "$dir/gen/beats.mjs" ] || cp "$here/beats.example.mjs" "$dir/gen/beats.mjs"
[ -f "$dir/gen/words.json" ] || cp "$here/words.example.json" "$dir/gen/words.json"
cp "$here/assets/"* "$dir/comp/assets/"
cp "$mix" "$dir/comp/assets/mix.m4a"
echo "ready: edit $dir/gen/beats.mjs and gen/words.json, then: cd $dir && node gen/beats.mjs"
