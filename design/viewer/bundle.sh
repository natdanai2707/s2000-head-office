#!/bin/sh
# Bundle the viewer into model/ and stamp a cache-bust version (git short hash + UTC time).
set -e
cd "$(dirname "$0")"
VER=${VER:-$(date -u +%y%m%d%H%M)}
npx esbuild app.src.js --bundle --minify --format=iife --outfile=../../model/app.js --log-level=warning
sed "s/__VER__/$VER/g" index.html > ../../model/index.html
echo "viewer built, version $VER"
