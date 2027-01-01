# Chicago 1871 · Ships, bridges and street details

These Chromium captures use the renderer and data from kevinrhaas/chicago at fdfba2c94c and the ten fixes below. Cameras and lighting are held fixed within each pair. The views isolate the affected objects or shader on purpose. They test the visual defects, without establishing historical accuracy or citywide frame rates.

| Ticket and observation | Before | After |
| --- | --- | --- |
| T-4940 · Tug wake 1,900 m away, 16 ms into a change from Full to Light. Opacity goes from 0.074 to 0.988 on this frame. Both settle at 0.074. | ![](wake-before-first.png) | ![](wake-after-first.png) |
| T-4941 · Green Bay rolling at 4.727 s. Maximum measured rigging drift over nine seconds fell from 47.34 cm to 0.032 mm. | ![](rig-before.png) | ![](rig-after.png) |
| T-4943 · Clark Street lamp. Feet and caps stay on all 88 lanterns when the 22 street spans swing. | ![](lamp-before.png) | ![](lamp-after.png) |
| T-4944 · Kinzie swing span. Extended ties carry 326 handrail posts across six railway spans on prefire terrain. | ![](rail-before.png) | ![](rail-after.png) |
| T-4945 · Rear legs now support the bench back across a 12.5 cm gap. | ![](bench-before.png) | ![](bench-after.png) |
| T-4946 · Shelter walls follow the roof pitch on both ends. | ![](pen-before.png) | ![](pen-after.png) |
| T-4946 · The trough meets the ground. | ![](trough-before.png) | ![](trough-after.png) |
| T-4947 · Crate slats now fit between the posts. Ray tests check overlapping surfaces from two angles. | ![](crate-before.png) | ![](crate-after.png) |
| T-4948 · At 18 m on Light, the cow and shadow regain full coverage from 50%. Balanced and Full shadows also keep full coverage through their transitions. | ![](cow-before.png) | ![](cow-after.png) |
| T-4949 · All 12 posts reach the curved roof and rail. | ![](rails-before.png) | ![](rails-after.png) |
| T-4949 · Fore carriage and rear springs connect both axles to the floor on still and running coaches. | ![](axles-before.png) | ![](axles-after.png) |

## Changes of detail

T-4942 uses a fixed bright test cloud over the water. The reflected cloud fades over 1.2 seconds. The Light endpoint skips the extra cloud sampling. The tests also reverse direction mid-transition.

| Renderer | Full | First frame | Midpoint | Light |
| --- | --- | --- | --- | --- |
| T-4940 original | ![](wake-before-full.png) | ![](wake-before-first.png) | ![](wake-before-mid.png) | ![](wake-before-light.png) |
| T-4940 revised | ![](wake-after-full.png) | ![](wake-after-first.png) | ![](wake-after-mid.png) | ![](wake-after-light.png) |
| T-4942 revised | ![](cloud-full.png) | ![](cloud-first.png) | ![](cloud-mid.png) | ![](cloud-light.png) |

## Cost and checks

The Full fleet update median in an isolated Node probe went from 0.61 to 0.71 ms. Rigging reuses the existing draws. Each moving street span adds 96 triangles and each bench adds 24. Each pen saves four. The Kinzie span, crate and still omnibus retain 2,928, 204 and 2,752 triangles respectively. The bridge clearance test measured at least 0.192 m.

Targeted checks include fleet geometry and movement, river sunlight and cloud transitions, bridge curves and rails, clearance, yard buildings, cast fittings, fire and distance fades, and omnibus route clearance. No map placements, routes, historical records or source photos changed.
