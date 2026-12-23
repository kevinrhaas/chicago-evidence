# Furniture and interiors · 23 December 2026

Evidence for the [furniture handover](https://github.com/kevinrhaas/chicago-tickets/blob/main/FURNITURE-HANDOVER.md). Captured on [dev](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#library) with build 1bd53f79b. The links below follow the live site as it changes.

## Repeat the inspection

Use headless Linux Chromium 154.0.8037.57, SwiftShader, device pixel ratio 1 and a fresh browser context. At 1280 × 800 use the opening camera, wait for the detailed status and fonts, then capture the viewer element only (`#piece-viewer` or `#room-view`) as JPEG quality 89. The two phone views use the full 390 × 780 viewport. These are visual samples. They provide no hardware performance measurements.

| View | Starting route | Action |
|---|---|---|
| [1812 chest](chest.jpg) | [Federal chest](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#piece/chest_of_drawers_federal_gchest_of_drawers_met2004) | Default |
| [1835 chair](windsor.jpg) | [Windsor](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#piece/chair_windsor_gchair_d1835) | Inspect front supports |
| [1871 chair](meeks.jpg) | [Parlor chair](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#piece/parlor_chair_g1871) | Inspect fabric and crest |
| [1904 sideboard](sideboard.jpg) | [Sideboard](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#piece/sideboard_1900_gsideboard_d1904) | Default |
| [Detailed](fridge.jpg) · [Simplified](fridge-simple.jpg) | [1933 refrigerator](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#piece/ice_box_gice_box_d1933) | Toggle simplified mode |
| [1893 parlor](parlor.jpg) | [New Jersey](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#inside/state_new_jersey_1893?room=0&view=3d) | Default |
| [Close](gallery.jpg) · [Whole room](gallery-whole.jpg) | [Woman’s Building](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#inside/womans_building_1893?room=0&view=3d) | Select whole room |
| [Living room](living.jpg) · [Kitchen](kitchen.jpg) | [House of Tomorrow](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#inside/house_of_tomorrow_1933?room=0&view=3d) | Open room indices 0 and 3 |
| [Phone list](mobile-list.jpg) · [Phone object](mobile.jpg) | [1933 furniture](https://dev.chicago.polecat.live/4d/dev/walk/architecture/#furniture?year=1933) | Open refrigerator from the 20 results |

## Repeat the inventory count

Check out [the measured revision](https://github.com/kevinrhaas/chicago/tree/1bd53f79b9b90d738271782cb6eaaa822f24673a/chicago/4d) with the generated GLBs present. From `chicago/4d` run `python3 /path/to/audit.py` using [this read-only script](audit.py). It reads the catalog, Architecture room index and GLB material metadata. Room inventories count repeated objects even if a plan has no 3D view. Sizes are file bytes before any runtime decoding.
