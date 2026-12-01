# Completed supplementary smoke

Original published smoke, official Playwright 1.56.1 / Chromium 141, Node 22.23.5, unchanged assertions on saved merge f6fa37421b.

| Leg | Result | Staged + always-on checks | Time |
| --- | --- | --- | --- |
| Mobile stage 5 | 30 passed, 0 failed | 17 + 13 | 9m23s |
| Desktop stage 5 | 30 passed, 0 failed | 17 + 13 | 16m48s |
| Mobile stage 14 | 149 passed, 0 failed | 136 + 13 | 8m33s |

All three have completed suite bodies, zero page errors, both vendor checks and original SMOKE PASS footers. Stage 5 measures all three detail tiers across its stand set; stage 14 includes 1904 integration. Desktop stage 5 exceeds the steward ten-minute command envelope and establishes no margin for it. No assertion or timeout was changed in this uncapped Cloud execution environment.

The runner ended normally after three of eight planned supplementary legs in the wrap window. Desktop stage 14 and both viewports of 10/11 remain unrun locally. These are not complete gate coverage. Full remote smoke/PR CI and payload measurement remain incomplete. See the final handoff and wrap-final receipts; newer Dev batches are not included in the f6fa build.
