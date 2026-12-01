# Living flora canonical source proof — prepared only

These are new external helpers. Only Python AST syntax checks have run. No helper was imported or executed against a source, PR, workflow, Git ref/index, browser, or release evidence. No app source was edited. Original helpers and old tree-refinement evidence remain unchanged.

## Exact project operation

The documented canonical workflow is `.github/workflows/chicago-4d-pr-lap.yml`, name **Chicago 4D — PR lap**, job `lap`, step `Lap every open PR`. The scoped dispatch body is `{"ref":"dev","inputs":{"only":"<actual PR number>"}}`. The step executes `bash .github/steward/pr-lap.sh` with `LAP_ONLY` equal to the actual PR number.

The normal process explicitly derives, commits and pushes without first running Native. Fresh CI then gates the actual pushed head and PR merge result. The complete 1475-step Native **before the manual commit** remains at its actual manual tree. Canonical source provenance is a separate claim. Final Native CI, both published smoke viewports, stock performance, moving/upload, preflight and visual qualifications must all be fresh for the final head before merge.

Drafts, `hold`, and live lap leases prevent this workflow from touching a PR. The new controlled handoff/watch helpers belong to the coverage agent. They require a freshly observed exact old head which is `mergeable:false` / `dirty`, save the intent before a single dispatch, release only the saved own marker by exact-OID CAS, restore draft on the actual changed head promptly, and reclaim a normal free own lap after the canonical run ends. They refuse to expose a mergeable old head or guess/repeat an ambiguous dispatch. Their finalized immutable snapshot is a required source certificate witness; a mutable request file is not.

## Pure verifier

`living_flora_canonical_refresh.py` exports:

```python
verify(repo, work, certificate_path, manual_receipt, final_head=None)
```

Importing is inert. Calling `verify` reads bounded local files and existing Git objects only, with lazy object fetch disabled. Missing objects refuse. It never fetches, checks out, regenerates, stages, commits, dispatches, changes refs, or executes app/gate tools. An explicitly requested XLSX equivalence uses the existing `openpyxl` reader only.

`manual_receipt` is the already-loaded actual manual-commit receipt dict. The caller/source loader still verifies the complete original before-manual Native raw logs, step coverage, original caps/readers/base and actual commit chronology. The certificate independently hash-binds that same actual receipt and Native qualification, and checks their tree/check/count identities. It does not follow old source chains.

The verifier returns `complete`, `head`, `tree`, `base`, `manual_base`, `pr`, `branch`, `manual_head`, `manual_tree`, `manual_counts`, `final_counts`, `chain`, and `certificate:{path,sha256}`. Each counts object has `runtime_steps`, `every_part_steps`, `declared_steps`, parsed independently from the corresponding actual Git `check.sh` bytes. It explicitly returns:

- `release_qualification_claimed:false`
- `no_local_native_pass_for_automation_head:true`
- `no_local_before_automation_commit_pass_claimed:true`

It has **no dependency on any final CI, preflight, smoke, performance, or visual result**. It must unlock source loading and dispatch before those results exist. Source-loading integration is owned by the independent release-review agent.

## Actual certificate schema

Required top-level fields:

| Field | Meaning |
| --- | --- |
| `schema` | literal `living-flora-canonical-refresh/v1` |
| `repository` | literal `kevinrhaas/chicago` |
| `pr`, `branch` | actual positive integer and actual `steward/...` feature branch |
| `from_manual_head` | actual sole manual commit H0 |
| `manual_commit_receipt` | bound actual receipt file |
| `manual_base` | original pre-work/manual policy baseline; actual manual commit's single parent |
| `owned_files` | exact complete set in the Native source receipt AND actual manual-base→manual-head Git delta |
| `links` | nonempty ordered actual canonical edges, each starting at the previous output |
| `head`, `tree`, `base` | actual last pushed Hout, its tree, and its actual merged Dev D |

A **bound file** is `{path,sha256}`; inert additional record metadata is allowed. Paths must resolve to actual files within `/workspace/work`, and the bytes must hash exactly. No guessed run, missing/partial log or expected future tree qualifies.

Every link requires:

- `from_head`, `head`, `tree`, `base`, `workflow_checkout`: full actual Git object IDs. `base` is actual merged Dev D, **not** the original manual policy baseline. `workflow_checkout` is the workflow/job `head_sha` and raw checkout witness; the workflow may start at an earlier Dev than its startup fetch merges. It must be an ancestor of actual D.
- `run_record`, `job_record`, `job_log`: bound full original REST run record, direct `actions/jobs/<id>` record, and complete original job transcript. The actual run must be scoped `workflow_dispatch` on Dev, correct repository/workflow, same attempt as the completed successful `lap` job/step. Raw transcript must show the actual checkout, `LAP_ONLY`, exact shell command, only the requested PR/branch section, and actual from→to pushed OID prefixes which resolve uniquely. A green run alone proves nothing.
- `handoff_record`: bound **immutable finalized completed control snapshot**. The verifier rehashes all retained artifacts and checks actual old dirty-head/own-marker guards, scoped persisted dispatch/run, exact own CAS release command/result and marker absence, actual changed head draft, and actual saved newly acquired own marker/message plus normal `--by` take command. `run_scope_proven:true` is mandatory; an uncertain POST is accepted only through `accepted_observed_by_scoped_run:true` after actual original log scope, never a timing-only candidate or legacy unscoped acceptance. The completed controller explicitly claims no canonical source/release qualification itself.
- `protocol_sources`, `driver_sources`, `derivation_sources`: the source maps below.
- Optional `merge_head`: actual auto-merge M. Omit only for direct regenerated `Lap[H,D]`. If provided, M must have exactly `[H,D]`; Hout must either equal M (no further derived delta), or have exactly `[M]` and the canonical Lap subject. No extra commit is allowed. All actual new commit seconds must fall within the actual canonical step interval.
- Optional `derived_deltas`: exact explicit paths, outside the owned feature set, whose final-vs-D delta is owned by the **reviewed manifest**. No glob or blanket generated-file allowance. Owner command and actual original gate verifier are checked; `hand_authored:true` refuses. Fresh full final Native CI proves re-derivation later.
- Optional `equivalent_containers`: exact map of extra paths to `gzip-bytes` (unchanged decompressed bytes) or `xlsx-cells` (unchanged sheet order/names/dimensions/cell values/formulas). Original container bytes/hash remain bound and retained. These cannot overlap derived deltas.

The source maps use repository-relative keys. Each entry is `{ref,sha256,retained?}`. `ref` must equal the category's exact actual ref. `retained`, when present, is a bound file containing those exact Git bytes. Retained bytes are **required** for workflow/script protocol entries. Other entries are independently rehashed from existing immutable Git blobs. Extra source entries are accepted only at that category's actual ref/hash.

| Map | Required paths | Ref |
| --- | --- | --- |
| `protocol_sources` | `.github/workflows/chicago-4d-pr-lap.yml`, `.github/steward/pr-lap.sh` | `workflow_checkout` |
| `driver_sources` | `.gitattributes`, `chicago/4d/tools/merge-queue.mjs`, `merge-changelog.mjs`, `merge-generated.mjs`, `merge-smoke-state.mjs` | actual `base` D |
| `derivation_sources` | `chicago/4d/tools/` + `rederive.mjs`, `derived_manifest.json`, `merge_additions.py`, `stamp-changelog.mjs`, `tickets.sh`, `ticket.mjs`, `compile_scene.py`, `publish.sh`, `resolve_id_collisions.mjs`, `compile_liberties.py`, `compile_source_use.py` | actual `head` Hout |

Workflow/script/drivers/rederive/merge-additions are pinned to the inspected protocol bytes. Manifest is pinned specifically to root-reviewed e7e629's SHA256 `14c9c923989eca492a4c9fd4d77eb8a200c282b4e380113ef47426e1a0b9d7f1`: only two new Tucker source-use resolves under the existing producer. Any other protocol/manifest change requires a new review and intentionally refuses. The retained connector record is `living-flora-dev-e7-derived-manifest-connector.json`; this pin uses its decoded content hash, not the JSON envelope hash.

## Content and step preservation

Every owned functional file must retain the exact fully Native-qualified manual bytes/mode, with no unexplained overlapping upstream change. Only exact append-only document composition and the specifically bounded exact STATUS prepend composition are accepted for shared prose. Every own compiled liberty row is preserved, all actual upstream rows/other JSON keys are preserved, liberty IDs cannot collide, exact own append-only liberty prose survives, and the source-use report differs from actual D only by the corresponding own liberty count. This is specific to this flora batch, not a general content-conflict resolver.

One separately root-authorized exact functional composition is permitted for `flora.js`: original8b2 parent, actual sole manual0a6f head, and the reviewed dbdd daylight-listener disposal patch. Whole B/H/D/F bytes and the exact upstream unified patch are pinned. Our two original WIND_SCENE import/vector changes must commute byte-for-byte with that one disposal change; actual D must include the reviewed upstream commit. At verification time, clean standard `git merge-file --object-id --stdout <Hblob> <Bblob> <Dblob>` must exit0 and reproduce the entire actual Hout file exactly. `--stdout` reads existing blobs without writing a result object/file/index/ref. The builder may propose only this precise known input/output combination. Unknown flora versions and every other functional overlap still refuse. This is automatic canonical integration provenance, never a new manual edit or re-labelled local Native pass.

Every final-vs-D path outside the owned set must be classified exactly as an explicitly enumerated trusted derived output or logical container equivalence. Unlisted renderer/data/test/research deltas refuse. The six original stock tools and limits must match original manual baseline, manual head, actual D and Hout. The same exact-byte rule also holds `check_harness.sh`, original `preflight.sh`, and the original `chicago-4d-{check,smoke,frame-time,moving-frames}.yml` workflows, preserving partition/cap/invocation semantics. A changed original pipeline is a new review, never an automatic source-proof allowance.

The actual final `check.sh` must equal actual D's gate. All complete original logical step/selftest calls—including quoted multiline commands/continuations and full argument bytes—must remain unchanged and ordered. All non-comment harness/control source must remain unchanged. New complete calls may be added and final counts are recomputed; a matching label with changed command bodies cannot pass. The 1475 manual count is never relabelled as a later count.

## Final source pin and preflight adapter

Final-source `base` stays the original pre-work/manual policy baseline. Add actual `canonical_refresh_certificate`, its required `canonical_refresh_certificate_sha256`, and `canonical_refresh:{base:<actual D>}`. Final `head/tree/source_sha256` and final step counts describe actual Hout, independently from the manual receipt. The release-review loader compares returned identities/counts and the actual D descriptor, not proof.base to p.base.

`living_flora_current_preflight.py` is an inert import with explicit `run(prefix=...,part='2/32')` / CLI entry point. Only a later parent-authorized invocation runs the unchanged original `bash tools/preflight.sh` on source-guarded Hout. It preserves the original fetch, original questions, strict readers/base, four jobs, supported native partition and original 590-second outer cap. It retains unique raw outer/three internal logs, hashes, actual counts/part footer, and checks source/certificate before and after. It refuses overwritten attempt filenames. The original three `/tmp/preflight-*.log` files require serialized use; the wrapper also takes an external lock for callers using it.

The adapter records original policy baseline separately from actual canonical D and actual fetched Dev. Any later Dev difference must satisfy the unchanged strict official-fold matcher; functional new drift refuses the qualification. The supplemental partition is not a full local Native claim. Set final-source `preflight_receipt` to the new actual receipt path before final merge guard. All final CI/smoke/perf/visual gates still must pass on Hout; no old head's success can fill coverage.

Initial syntax-only helper revisions were preserved under `living-flora-canonical-helper-revisions/initial-syntax-only/`. The accompanying preparation receipt records current helper/interface hashes and syntax scope only. No prepared template is a passing certificate.
