# Actual app photo-people review — T-3836, T-3839, T-3847, T-3848

Source tree: `a96af337eb0a8179ae00ffd05b6a4f03e901ca06`. Appearance review is complete; the full native release gate is still running. This is not a dev deployment or a release-check pass.

These are actual published-app screenshots, with native people, lighting, materials, natural blink animation and detail tiers. The camera is framed for review; neighbouring people are hidden. No face is pasted into a screenshot. Sidecars retain exact source and received asset/module hashes. Chromium SwiftShader supplies visual evidence, not physical GPU timing.

Photographic iris/sclera pixels are kept on the eye surfaces. Moving lids receive neighbouring skin gradients from all five supplied face views. Dorothy and Alice use revised fitted heads and period skins; generated unseen angles remain reconstructions. The original Grey mapping is retained. Native coarse geometry and photographic hair edges remain visible at extreme close range; perfect photographic realism is not claimed.

| | Open | Half blink | Closed |
| --- | --- | --- | --- |
| Dorothy | ![](lid-final-native/dorothy-open.png) | ![](lid-final-native/dorothy-mid-blink.png) | ![](lid-final-native/dorothy-closed.png) |
| Alice | ![](lid-final-native/alice-open.png) | ![](lid-final-native/alice-mid-blink.png) | ![](lid-final-native/alice-closed.png) |

![Dorothy in the app](stirling-final-native/dorothy-lod0-face-0.png)

![Alice in the app](stirling-final-native/alice-lod1-face-0.png)

![Dorothy on Light](stirling-final-native/dorothy-lod2-face-0.png)

![Alice on Light](stirling-final-native/alice-lod2-face-0.png)

[All 22 current app angle, detail and body/mobile views](stirling-final-native/) · [All nine blink comparison frames](lid-final-native/)

Importer 34 tests, historical binding checks, all 411 canonical rebuilds and exact preservation of existing catalog photos/head records/atlas images pass. New two named skins add at most 11.34 MiB of RGBA8 textures with mipmaps through the existing rendering path. Crowd atlas dimensions and budget remain unchanged. No physical GPU FPS result is claimed.
