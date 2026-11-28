# Better Trees refinement — PR #2443

Current test head: `e16b16d95772db1b06b5a3346b63c0b7540a7466`, tree `cdb6c2403e042e17af7bde31fb476ad6a072e8dc`. [PR #2443](https://github.com/kevinrhaas/chicago/pull/2443) carries T-3740, T-3833, T-3834 and T-3835. **The Dev merge is still pending.**

The current-source published seasonal review is complete: **40 Full views** cover every year and season at desktop and phone sizes, plus eight 1871 entrance views. All machine checks passed with zero page/shader errors. Fourteen selected current images were actually inspected and hash-ledgered. The original QA fixture and 590-second per-invocation cap were unchanged; the heavy 1904 desktop used two complete season partitions.

Current release preflight passed in 198.56 seconds. Five focused existing regressions also passed, covering seasonal growth, tree motion, cached gusts, 1871 handoff and the newly integrated fire crowd. **Complete Native CI (1,466 unique checks), the full published smoke and the original stock matrix remain pending.** Focused tests and screenshots do not count as a complete Native or hardware-performance pass.

[Fresh current seasonal views](current-head-seasonal-views/) · [Current source and review records](release/)

The branch integrates current Dev through GitHub's standard branch update. The result exactly matched read-only merge preparation, preserving all 20 fixed feature files and the own Main seasonal date/rebuild delta. Six original measuring tools and policies remain byte-identical. No CPU alias or timing limit was changed.

The trees have more varied leaf-spray direction/depth, joined bark coordinates and softer collars/roots using the existing faces. Species/variant timing opens spring leaves and sheds autumn leaves gradually while preserving supporting branches and surviving buds. Fine leaf wind agrees between colour and shadows; Light leaves out the extra flutter. Relocating 807 of 6,693 1871 street trees clears approach and furniture envelopes, including five affected Water Tower stems. Placement and timing remain declared reconstructions.

**Visual limitation:** the 1904 winter yard has very dark building and branch shadow faces. Current observations and historical comparison files are retained under `visual-limitations/`. Bare branching is present, but this stand limits visual assessment. No lighting repair or photographic fidelity is claimed.

`h2-feature-qualification/` retains the historical complete H2 Native and 104 all-tier views. `h3-partial-integration/` retains 28 completed H3 views and partial CI, retired when Dev advanced. These older results remain bound to their original sources and never count as current-head qualification.

The exact reviewed CC0 human parent inputs remain in the app's research directory, guarded by the original revision/object/length/SHA-256 requirements and excluded from the published payload. They are not duplicated in this evidence bundle.

This is a visual-review checkpoint, not a merge or served-Dev receipt. `manifest.json` binds the archived bytes; current CI evidence will be added when its qualification completes.
