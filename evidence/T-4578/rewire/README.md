# T-4578 pick-up kit: the 18 pieces for the 1871 houses

Everything for PR 3282 is on branch `claude/project-thread-yh5mji` of the code repo. This kit is only needed when a merge of `dev` conflicts in `interiors/furniture/models.json`, which every furniture stream edits.

Files: `picks.json` (the 18 pieces: kind, source, credit, true height, turn), `bath_drawn.glb` (the bath after `tools/ai3d_pilot/stretch_glb.py` lengthened it), `mattress.py` (mattress companions for the bedstead, cot and crib). The other 17 source GLBs are in the project files folder `ai3d-pilot-2026-12-17/ten-streams/l4-out/l4-51653033604/`; the finished GLBs are already on the branch in `interiors/furniture/generated/1871/`.

Merging dev, from `chicago/4d`:

1. `bash tools/setup-merge-drivers.sh; git merge --no-edit origin/dev`
2. On conflict take dev's copy (`git checkout --theirs`) of `interiors/furniture/models.json`, `renderers/web/architecture/pieces.json`, `pieces.webp`, `data/liberties.json`, `docs/measurements/source_use_coverage.md`. In `docs/LIBERTIES.md` keep both sides, dev's entries first, and check that dev's last entry still has its `**Recorded:**` line.
3. If models.json conflicted: `python3 tools/ai3d_pilot/wire_generated.py picks.json --era 1871 --scene`, then `python3 mattress.py interiors/furniture/models.json`, `python3 tools/stamp_furniture_media.py`, `node tools/architecture_thumbs.mjs`.
4. Always: `python3 tools/compile_liberties.py`, `python3 tools/compile_source_use.py`, then the interiors tests (`for f in tools/test_interiors_*.mjs; do node $f; done`) and commit the merge.

Left undone, with no ticket: bureau, washstand and desk (the L4 ran out of memory on them twice; cut-outs are in `tools/ai3d_pilot/inputs/1871/ai/houses/`, jobs in `l4/jobs-1871-houses.json`), the dining `table` (drawn as a small drop-leaf, rejected), and a look on a real GPU.
