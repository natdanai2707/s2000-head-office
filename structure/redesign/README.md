# Redesign-light (lightest steel), branch `redesign-light`

Surf picked the lightest scheme on 6 Dec 2026. Status and numbers: `design/DESIGN_STATE.md`, section "Redesign-light".

- `tools/run_opt.py`: options A-E per design group (rolled, castellated, cellular, truss joist, build-up), lightest passing each. -> `out/opt_results.json`
- `tools/scheme.py`: lightest and rolled-only schemes, checked together. -> `out/schemes.json`
- `tools/report.py`: STOP sheet. -> `out/STOP_COMPARE.png`, `out/STOP_3D.png`, `out/STOP_DETAIL.md`
- `out/members_baseline.json`: Phase 3 baseline the optimiser starts from.
- The chosen profiles live in `structure/model/scheme.json`; `structure/tools/run_all.sh` builds the BIM from it (section library `structure/tools/xsec.py`, checks `structure/tools/xchecks.py`, plate nesting `structure/tools/redesign_fab.py`, sheets `structure/tools/drawings_redesign.py`).
- Baseline rebuild: `S2K_BASELINE=1 sh structure/tools/run_all.sh`.
