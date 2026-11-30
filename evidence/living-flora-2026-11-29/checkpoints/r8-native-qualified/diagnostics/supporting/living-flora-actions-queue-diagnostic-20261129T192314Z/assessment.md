# Living flora PR 2500: Actions queue diagnostic

Snapshot taken 2026-11-29T19:23:16.719310+00:00; assignment samples completed 2026-11-29T19:23:49.599149+00:00. These are sequential read-only observations, not an atomic capacity measurement.

Manual app source is saved at commit `0a6f076ef01b487b9bae9fd4b894f75b4f8a4892`, tree `277a9e0d96d3338a59a98e2e4fe1a7df8de58070`. The requested canonical workflow checks out Dev `79c238dca750617a1d262f6354346f6c4f2f165d` and is run [46298918923](https://github.com/kevinrhaas/chicago/actions/runs/46298918923). This diagnostic does not rerun or qualify app tests.

The lap job `141459096459` is `queued`, requests `ubuntu-latest`, has `runner_id=0`, an empty runner name, and zero steps. Its API `started_at` equals its creation timestamp (`2026-11-29T19:05:41Z`); that timestamp does not establish runner assignment or execution. Run creation was `2026-11-29T19:05:40Z`.

The exact workflow bytes at the workflow checkout have SHA-256 `a1afe2e882e3246c50e6674dc513b30f16ac4ab13b1665d6c2bd5d3be95802cc`. They define workflow-level concurrency group `chicago-4d-pr-lap`, `cancel-in-progress: false`, `runs-on: ubuntu-latest`, and a 55-minute job timeout. The latest 100 workflow runs contain only this one unfinished lap. The exhaustive repository status-filter responses contain no other queued, running, pending, waiting or requested lap. Thus there is no visible competing lap occupying its serial group. No other workflow source was exhaustively audited for a deliberate reuse of this exact group name.

Repository run-state snapshot: 22 queued, 4 in_progress, 1 pending (a separate gate), zero waiting and requested. Queued workflow counts: {'Chicago 4D — PR lap': 1, 'Chicago 4D — merge ready': 1, 'Deploy to GitHub Pages': 1, 'Chicago 4D — stuck PR report': 3, 'Chicago 4D — fold changelog entries': 1, 'Chicago 4D — gate': 10, 'Chicago 4D — moving frames': 1, 'Chicago 4D — content build': 4}. These counts describe runs, not concurrent assigned jobs. A sampled old content-build run `46282222617`, itself reported queued at the first snapshot, had 38 jobs: 31 completed, 5 queued and 2 in_progress. Its two active hosted jobs had assigned runners, including one allocated at 19:22:06 UTC. Other sampled hosted jobs also ran. Runner scheduling is therefore making progress, although queued jobs span several workflows and both ubuntu-latest and ubuntu-24.04.

The previous lap `46287669138`, job `141425574571`, waited 53m32s between job creation and actual assigned-runner start, then executed for 55m15s. It finished cancelled in the lap step. Its timing is consistent with the committed 55-minute timeout; the API conclusion alone does not establish who initiated cancellation. The retired automatic lap `46298372981` is completed/cancelled and is not an active competitor.

Official public GitHub Status at the snapshot reported All Systems Operational, Actions operational and no unresolved incidents; page updated 19:09:15 UTC. This does not rule out unreported or account-specific queuing.

Assessment: the present wait is before runner assignment and appears broader than the PR-lap serial group. These endpoints do not expose owner-wide hosted concurrency entitlement, all other repositories' running jobs, billing limits or global hosted-runner availability. They cannot distinguish an account concurrency limit from hosted-service scheduling/capacity. No confirmed GitHub incident, test failure, secret failure or completion ETA is established by this record.

All operations in this diagnostic were GET requests and local reads, plus new external evidence files in this directory. No dispatch, cancellation, retry, browser, test, source edit, index/ref change or credential inspection occurred.

Raw endpoint responses and SHA-256 receipts are in [diagnostic.json](diagnostic.json) and [assignment-supplement.json](assignment-supplement.json). The former records every request path and observation window, exact workflow-checkout pin and manual source identity. The latter records sampled actual job assignment metadata. Results can become stale as the queue advances.
