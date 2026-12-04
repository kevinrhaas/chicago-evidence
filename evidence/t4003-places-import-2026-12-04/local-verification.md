# Places import and Visitors verification

Run on December 4, 2026, at 18:55 UTC. The application base was `8715e7998d17b38e40190991965cbe155c719a6b`. The staged tree after the browser test fixes was `f34053a4cd1410db2a19b15d90b17781f3a31055`. The [integrated recovery patch](https://github.com/kevinrhaas/chicago-evidence/blob/fccf92e956ad04046ab2dffa906db8301bdac672/evidence/t4003-places-import-2026-12-04/integrated-release.patch) has SHA-256 `db8f648b19a4283dc76f343e491f8b1f5ee617090de435f25bd77c6188637788`.

| Local check | Observed result |
| --- | --- |
| Published Places launcher and private CPU conversion | Both launcher doors passed. Invalid and incomplete selections sent zero upload requests. The starter and worker refused fixture accounts with only Cloud or app-preview access. Two accounts imported the same synthetic room separately. Each model had 14 triangles and five source textures. A review flag persisted through restart. Cross-account model, save and delete requests were refused. |
| Worker process entry point | A second process could not take the private storage lock. Unsigned readiness and upload requests returned 401. The job count stayed at zero. |
| Fresh Firestore emulator and Visitors console | The existing 64 launcher rights checks passed. A new account and a returning account entered a public Place. Login alone did not create a visit. A double click recorded one entry. The real 1835 door recorded its year. All nine environment and surface combinations passed, including displayed counts, CSV, JSON, person detail, owner privacy and staff access. |
| Public regressions | Wine Store and Aon Lobby passed the existing desktop and phone Chromium scenarios. The historical launcher passed its desktop, phone, deep-link and Cloud-consent checks. |
| Local builds | The official dev preview assembler completed. All four year packs verified after the preview restamp. Desktop and phone Chromium loaded the nested Places launcher with both preview-relative public links, its waitlist, no active file control and zero POST requests. |
| Offline rules and unit checks | The rules dry run listed 31 collections. The Visitors console, sign-in, starter, archive, account controls, launch rights and app preview suites passed. Project gate part 2 passed 388 checks. |

The original public layout run sampled an opening animation at two different times. Its rerun measured the completed transition in one frame. The first Visitors export run timed out waiting for a download. The final fresh rehearsal waited for the visible row count and enabled export control and passed.

The first project gate part 1 on the replacement machine lacked historical reference files, the older sites and public films. The complete tracked checkout has been restored. At this checkpoint the replacement part-1 verdict, parts 3 and 4, full renderer smoke, application commit, PR, and exact-head remote checks were outstanding. Both ticket claims remain in place.

The emulator used fixture identities. No hosted Firebase write, paid worker, shared rules deployment or production release was exercised. The dev rules workflow targets the shared Firebase project. Keep the merge paused pending an isolated rollout and complete gates. The original Aon attachment was unavailable. Four candidates in the synthetic mesh represent unconfirmed fragments. Geometry cleanup, semantic confirmation and cleaned-model export remain open.
