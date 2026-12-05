# Places Walk speed on merged Navigator
     
The [Walk speed change](working-84d6e9da3018.patch) applies to the [Navigator dev merge](https://github.com/kevinrhaas/chicago/pull/2687) at `5dfbebe2af684d6a2b5b4de756c6691dc6a064c1`. The candidate tree is `80c7f574aebee83e15588cc999eb215f28bdcbc4`.

Both room entry points passed the Move setting, persistence and input tests on desktop Chromium and emulated touch. At the default 1.2 m/s, full and half input covered 0.600 m and 0.300 m in 0.5 s. At 2.9 m/s the distances were 1.450 m and 0.725 m. Using the keyboard, the Wine Store camera advanced 0.773 m in 0.267 s. The browser gamepad fixture advanced 0.393 m in 0.300 s at 0.45 effective input. The touch joystick advanced 0.404 m in 0.267 s at 0.52 effective input.

Both views also passed four-mode, furniture, saved-layout and independently reopened Blender export checks in both rooms. Desktop covered Escape and exposed-canvas pointer recapture. These measurements used local preview bytes. Project release gates are recorded separately.
