#!/bin/sh
# Bundle the viewer into model/ and stamp a cache-bust version (git short hash + UTC time).
set -e
cd "$(dirname "$0")"
VER=${VER:-$(date -u +%y%m%d%H%M)}
npx esbuild app.src.js --bundle --minify --format=iife --outfile=../../model/app.js --log-level=warning
sed "s/__VER__/$VER/g" index.html > ../../model/index.html
echo "viewer built, version $VER"
python3 ../tools/walk_openings.py
python3 ../tools/plan_labels.py
npx esbuild walk.src.js --bundle --minify --format=iife --outfile=../../walk.js --log-level=warning
sed "s/__VER__/$VER/g" walk.html > ../../index.html
echo "walk built, version $VER"
