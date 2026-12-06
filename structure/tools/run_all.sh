#!/bin/sh
# Phase 3 steel BIM: full rebuild from the DAE. Run from the repo root: sh structure/tools/run_all.sh
set -e
cd "$(dirname "$0")"
python3 extract_steel.py     # DAE -> work/*.pkl
python3 layout.py            # members.json (measured + ASSUMED)
python3 analysis.py          # analysis, sizing, utilisation -> members.json, calc/results.json
python3 solar.py            # annual sun shading on the south roofs -> out/pv/
python3 pv_layout.py        # 33 PV panels -> ../../model/pv.json, out/pv/PV_LAYOUT.png
python3 connections.py       # connection design -> model/connections.json
python3 fab.py               # cut lengths, splices, part / assembly marks
python3 redesign_fab.py      # build-up plate strips, shop splices, 5x20 ft nesting, cellular cutting (redesign-light only)
python3 ifc_export.py        # out/S2000_HQ_steel.ifc
python3 ifc_check.py         # out/IFC_CHECK.md
python3 bom.py               # out/S2000_HQ_steel_BOM.xlsx
python3 web_export.py        # ../../model/steel.json (viewer layer)
python3 old_frames.py        # ../../model/old_frames.json: architect members the BIM replaces (viewer hides them)
python3 ../../design/tools/furniture.py   # ../../model/furniture.json: tables + chairs, clash-checked vs DAE + BIM steel
python3 clash.py             # out/CLASH_REPORT.md
python3 dxf_export.py        # out/*.dxf
python3 drawings.py          # drawings/*.pdf, S-xxx.png
python3 calc.py              # calc/CALC_REPORT.pdf
python3 docs.py              # README.md + index.html
