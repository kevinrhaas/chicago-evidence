# Public Navigator on the hosted development site

The [dev deployment](https://github.com/kevinrhaas/chicago-dev/actions/runs/47475661182) succeeded. Its [build stamp](https://dev.chicago.polecat.live/4d/dev/build.json) reported `249f9a70e`, which includes [Navigator #2687](https://github.com/kevinrhaas/chicago/pull/2687).

Desktop Chromium and a 390 × 780 emulated touch viewport each followed the [Places launcher](https://dev.chicago.polecat.live/4d/dev/places/) to the Wine Store and Aon Lobby, entered the actual rooms and found Scanned selected on arrival. The four mode controls were visible, Restored activated on input, and its Export model button appeared in both rooms. The browser reported zero page errors. This hosted check observed the button. The separate independent GLB readback is in the [release receipt](dev-release.md).

Chromium’s native trust store rejected the workspace proxy certificate. The successful hosted test fetched the actual app and raw published model URLs with system-CA-verified HTTPS GETs and passed their response bodies and headers to Chromium. The transport allowed only the dev site and raw asset host and recorded zero write requests. It used the application’s ordinary WebDriver mode and no signed-in user.

```
desktop Wine Store https://dev.chicago.polecat.live/4d/dev/places/wine-store/ real hosted entry, default Scanned, four modes, Restored export control
desktop Aon Lobby https://dev.chicago.polecat.live/4d/dev/places/aon-lobby/ real hosted entry, default Scanned, four modes, Restored export control
Read-only browser requests for both rooms desktop
emulated phone Wine Store https://dev.chicago.polecat.live/4d/dev/places/wine-store/ real hosted entry, default Scanned, four modes, Restored export control
emulated phone Aon Lobby https://dev.chicago.polecat.live/4d/dev/places/aon-lobby/ real hosted entry, default Scanned, four modes, Restored export control
Read-only browser requests for both rooms phone
```
