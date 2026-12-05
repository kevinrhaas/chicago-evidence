# Full renderer checks on importer draft #2691

GitHub ran these workflows on `4dcd3a4c2127919ec55c71e9b461e5c8fcfa1345`, the existing draft with the pointer-lock fix and the isolated identity rehearsal. The unfiltered [390 × 780 mobile renderer](https://github.com/kevinrhaas/chicago/actions/runs/47551498263) passed 748 checks with zero page errors. All 15 repository desktop stages passed, totaling 728 stage-specific checks and zero page errors in each stage. Their always-on assertions repeat in every stage and are counted separately. The [still-frame and memory matrix](https://github.com/kevinrhaas/chicago/actions/runs/47551581031) passed all 21 jobs. These are synthetic browser profiles. The eight-part [code gate](https://github.com/kevinrhaas/chicago/actions/runs/47549218541) and [moving-frame and upload-release workflow](https://github.com/kevinrhaas/chicago/actions/runs/47549218581) also passed on this commit.

Desktop stage 2 recorded a genuine first-attempt failure. The 1835 historical X-RAY renderer check measured 11,865 draw calls against a limit of 8,900. It reported 114 passes, one failure and zero page errors. On the only retry, the same commit with the same limit passed the X-RAY assertion and all 115 checks. The successful assertion does not print its measured draw count. The historical scene data, assets, main renderer and smoke script match this draft's dev merge base `c9b1fa5a`. These observations do not establish the cause of the variation. [First attempt](https://github.com/kevinrhaas/chicago/actions/runs/47551507487/attempts/1) · [Unchanged retry](https://github.com/kevinrhaas/chicago/actions/runs/47551507487/attempts/2)

| Desktop stage | Stage-specific checks | Always-on checks | GitHub run |
| ---: | ---: | ---: | --- |
| 1 | 83 | 13 | [Run 47551502829](https://github.com/kevinrhaas/chicago/actions/runs/47551502829) |
| 2 | 102 | 13 | [Run 47551507487](https://github.com/kevinrhaas/chicago/actions/runs/47551507487) |
| 3 | 94 | 13 | [Run 47551512264](https://github.com/kevinrhaas/chicago/actions/runs/47551512264) |
| 4 | 29 | 13 | [Run 47551516815](https://github.com/kevinrhaas/chicago/actions/runs/47551516815) |
| 5 | 17 | 13 | [Run 47551521058](https://github.com/kevinrhaas/chicago/actions/runs/47551521058) |
| 6 | 7 | 13 | [Run 47551525163](https://github.com/kevinrhaas/chicago/actions/runs/47551525163) |
| 7 | 26 | 13 | [Run 47551530151](https://github.com/kevinrhaas/chicago/actions/runs/47551530151) |
| 8 | 9 | 13 | [Run 47551534418](https://github.com/kevinrhaas/chicago/actions/runs/47551534418) |
| 9 | 14 | 13 | [Run 47551539364](https://github.com/kevinrhaas/chicago/actions/runs/47551539364) |
| 10 | 18 | 13 | [Run 47551544653](https://github.com/kevinrhaas/chicago/actions/runs/47551544653) |
| 11 | 8 | 13 | [Run 47551550066](https://github.com/kevinrhaas/chicago/actions/runs/47551550066) |
| 12 | 16 | 13 | [Run 47551555629](https://github.com/kevinrhaas/chicago/actions/runs/47551555629) |
| 13 | 146 | 13 | [Run 47551562253](https://github.com/kevinrhaas/chicago/actions/runs/47551562253) |
| 14 | 136 | 13 | [Run 47551568036](https://github.com/kevinrhaas/chicago/actions/runs/47551568036) |
| 15 | 23 | 13 | [Run 47551574953](https://github.com/kevinrhaas/chicago/actions/runs/47551574953) |

The public repository used standard Ubuntu GitHub-hosted runners. The workflow's publish step built a temporary mirror on each runner. The content bake was not dispatched. Its workflow treats a manual dispatch as an explicit full bake and can push generated changes, open a PR or publish release assets. The draft's own diff contains no bake trigger paths, and T-4003 and T-4004 both declare `needs_bake: false`. No public launcher, shared Firebase routing, hosted import service or production deployment changed. Hosted CPU/volume acceptance and the cross-project identity and reporting work remain open. [Hosting requirements](https://github.com/kevinrhaas/chicago-evidence/blob/24760bd7ae702083d8da2f3a06c72fd207def1d3/evidence/t4003-places-import-2026-12-04/cloud-play-cpu-design.md)
