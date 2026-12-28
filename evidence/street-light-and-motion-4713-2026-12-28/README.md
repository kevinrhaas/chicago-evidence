# Chicago 4D · Street light and motion

Chromium with SwiftShader rendered these isolated test scenes from the Chicago 4D modules. Baseline commit `bc06703c99333849c3a7f9b700dceb853030de2e`. Each pair holds the camera, time, lighting, and layout fixed. The studies sample actual renderer behavior on test layouts. They do not establish historical placement or full-town performance.

## 1835  /  24 stars · When the wind lets up

Follow the bottom stripe. At 1.8 m/s the loose corner dips below the fastened edge. The old flag kept its reach even in a light wind. The flagstaff and the artwork are the same in both frames.

Before | After
--- | ---
![Before](lull-before.png) | ![After](lull-after.png)

## 1871  /  37 stars · A flag under tension

At 5.4 m/s the cloth stretches out. Watch how the angled folds break the stripes near the free edge while the edge at the pole stays fixed. The renderer uses wind speed from the weather controls.

Before | After
--- | ---
![Before](breeze-before.png) | ![After](breeze-after.png)

## 1812  /  15 stars · At a standstill

With the wind set to zero, the cloth hangs close to the pole. The earlier flag continued to wave even in still air. The calm check compares two frames 300 milliseconds apart.

Before | After
--- | ---
![Before](still-before.png) | ![After](still-after.png)

## 1871  /  Night · Pools of gaslight

Look at the pavement around the nearest two lamps. The light spreads across the walk and falls away into the darker middle of the street. The height of the lantern now determines how quickly the light fades.

Before | After
--- | ---
![Before](1871-before.png) | ![After](1871-after.png)

## 1904  /  Twilight · A light against the blue

Follow the row of lamps toward the end of the block. The close view shows how the light changes from the lantern to the ground. The burner now shines through the glass while the iron frame stays dark.

Before | After
--- | ---
![Before](1904-before.png) | ![After](1904-after.png)

## 1871  /  Daylight · Across the street, in the glass

Look above the books for the upper floors of the opposite buildings. A small change in the slope of the glass bends the reflection without moving the window frame. The reflected street uses simplified buildings. The view through the pane uses the existing room artwork.

Before | After
--- | ---
![Before](day-before.png) | ![After](day-after.png)

## 1871  /  Dusk · A lit room behind glass

Look for the reflected shop lights in the dark pane beside the plates. The glass returns more light at a shallow angle, leaving less of the room visible. Both views use the same room, camera position and lighting.

Before | After
--- | ---
![Before](dusk-before.png) | ![After](dusk-after.png)


[Six seconds of synchronized flag motion at 3.2 m/s](./Chicago_4D_Flag_Motion.mp4)
