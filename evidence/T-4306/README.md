# T-4306 (People H20) — an upper arm's roll spread down a straight arm

Build: kevinrhaas/chicago branch `claude/project-thread-ghwt7p` on dev 11838e15d, 2026-12-24.
Renderer: headless Chromium (Playwright), SwiftShader (software GL), no GPU. Hardware claims need real hardware.

## What changed

`renderers/web/js/human-joints.js` `ROLL`: an upper arm turned about its own line (an arm raised
forward overhead turns it ~155 degrees from the arms-out bind pose) keeps 20% of the turn at the
shoulder, the elbow 35%, the wrist 45%, while the elbow is straight (tapered off between 15 and
45 degrees of bend, and as the forearm already carries its own turn). Hands are left exactly where
and how they were (1e-5 mm, 1e-5 degrees over every body, level, pose and clip frame).

## Measures (`node tools/test_human_joints.mjs --json`, joints.json.gz)

35 bodies x 4 levels, CPU linear blend skinning of the skin mesh, p05 of posed/bind distance from
each joint centre (1 = unchanged):

| reach overhead, front | before median / min | after median / min |
|---|---|---|
| shoulder | 0.309 / 0.228 | 0.751 / 0.745 |
| elbow | 0.997 / 0.996 | 0.898 / 0.897 |
| wrist | 1.000 / 1.000 | 0.855 / 0.853 |
| arm's worst joint gain | | median 0.44, min 0.36 |
| spiked skin edges (all skins) | 700 | 32 |

Town layers at LOD0 (greeting, talking, hands on hips, behind back, every carried load): 560 arms
measured, worst joint better on 29, worse on 3 (at most 0.0048). Every other pose unchanged.

## Pictures

`tools/human_walk_strip.html` (dressed figure through humans.js, LOD0), arms posed from the bind
pose inside the joint layer's `apply` (shoot.cjs), front view. Before = dev's human-joints.js, after =
this branch's; nothing else differs.

- raise.png / maid.png: the raise at 0, 40, 80, 120, 155 degrees (desktop, 900 px frames scaled).
- up.png, fwd.png, mup.png: 155 and 80 degrees, desktop 900x900.
- ph.png, phf.png: the same at a phone viewport (390x780, scale 2).

Run: serve `chicago/4d` on 127.0.0.1:8765, then `node shoot.cjs after billings_august_1904_stable_helper out 900 900 1`.

## Limits

Not touched: knees and hips in a kneel or sit (p05 0.71-0.73), the elbow's crease folded, the skin
between chest and arm in a lift, the crotch seam. These need pose-space correctives baked with the
assets. No device or GPU run; no motion capture comparison.
