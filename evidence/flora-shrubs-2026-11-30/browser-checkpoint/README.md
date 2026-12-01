# Browser validation checkpoint

The source and publication are fixed at proposed PR merge `f6fa37421b1576e0b88c9e64fb5a6c024e0b7116`. This folder contains diagnostic and incomplete runs; it establishes no full smoke or boot-payload pass.

Three unchanged payload attempts timed out at the original90-second scene-ready wait before reporting bytes. The isolated official CI-browser attempt includes a logging-only observer snapshot: scene ready at83.9seconds, no captured page/console/request errors. The original command still exited2. Preserve that verdict; do not call it a byte-budget breach or pass.

The initial system-browser full crawl was deliberately interrupted to use the official CI browser for remaining focused sections. Its original partial log and interruption sidecar are retained. Full remote20-leg coverage and required PR CI are still necessary.

`final-smoke-run-index.json` pairs all20 chronological dispatch requests to their resulting runIDs. Actual stage/viewport and pass verdict must be read from the eventual original job logs. `final-ci-20261201T0503Z.json` contains actual unassigned job states. The final handoff supersedes these dated pending states.
