#!/bin/sh
# Bundle the viewer into model/ and stamp a cache-bust version (git short hash + UTC time).
set -e
cd "$(dirname "$0")"
VER=${VER:-$(date -u +%y%m%d%H%M)}
npx esbuild app.src.js --bundle --minify --format=iife --outfile=../../model/app.js --log-level=warning
sed "s/__VER__/$VER/g" index.html > ../../model/index.html
echo "viewer built, version $VER"
if [ -d ../../model_c ]; then cp ../../model/app.js ../../model_c/app.js; sed "s/__VER__/$VER/g; s/PRELIM 3/แบบ C ฮวงจุ้ย/" index.html > ../../model_c/index.html; fi
if [ -d ../../model_d ]; then cp ../../model/app.js ../../model_d/app.js; sed "s/__VER__/$VER/g; s/PRELIM 3/แบบ D ฮวงจุ้ย/" index.html > ../../model_d/index.html; fi
if [ -d ../../model_e ]; then cp ../../model/app.js ../../model_e/app.js; sed "s/__VER__/$VER/g; s/PRELIM 3/แบบ E โถงแอร์/" index.html > ../../model_e/index.html; fi
if [ -d ../../model_f ]; then cp ../../model/app.js ../../model_f/app.js; sed "s/__VER__/$VER/g; s/PRELIM 3/แบบ F โถงลมโกรก/" index.html > ../../model_f/index.html; fi
python3 ../tools/walk_openings.py
python3 ../tools/plan_labels.py
npx esbuild walk.src.js --bundle --minify --format=iife --outfile=../../walk.js --log-level=warning
sed "s/__VER__/$VER/g" walk.html > ../../index.html
echo "walk built, version $VER"
