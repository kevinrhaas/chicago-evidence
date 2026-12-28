# Chicago 4D · Outdoor light

Matched Chromium captures of the existing Chicago 4D renderer. Each pair fixes the model, camera, time, exposure and lighting. Components are isolated for review. No full-town performance claim. Baseline code 990bec896afe49ea1adc6bbf51f4b74f1d1d4ce9.

## Sunlight along the cloud edges

Follow the bright upper edges. The thinner parts catch the evening sun while the thicker bases stay cool. The sky uses the sun position for July 1 at 6:30 pm, local mean time. The light now depends on how much cloud lies between each point and the sun.

Before | After
--- | ---
![Before](sky-east-before.png) | ![After](sky-east-after.png)

## A cloud against the setting sun

Look just above the large cloud. A warm line separates its sunlit rim from the blue-grey face below. At 6:55 pm the sun sits just over six degrees above the horizon. The sky keeps the same cloud shapes and the same amount of light passing through to the ground.

Before | After
--- | ---
![Before](sky-west-before.png) | ![After](sky-west-after.png)

## A path of light across the water

Watch the center of the reflection. Short, repeating lines give way to broader patches that move with the waves. The surface uses the same six wind waves for reflected sky and direct sunlight. This study isolates the river material with the camera 2.7 m above the water.

Before | After
--- | ---
![Before](river-low-before.png) | ![After](river-low-after.png)

## Reflections from above

Look at the breaks in the sunlit water. The pattern follows the tilt of each wave. The camera rises to 7 m and the sun is higher for this pair. Smoothing distant highlights helps prevent tiny ripples from sparkling as the camera moves.

Before | After
--- | ---
![Before](river-high-before.png) | ![After](river-high-after.png)

## Ridges in the bark

Look for the pale ridges and olive patches near the foot of the tree. The darker grooves now stand out in the shade. The renderer compares each ridge with the surrounding bark using a coarser copy of the existing texture. The fixed row of elms is a test layout.

Before | After
--- | ---
![Before](elm-before.png) | ![After](elm-after.png)

## Light from the other side

Compare the deep fissures with the raised edges. The effect follows the grain around the trunk. This closer view reverses the light for both frames. The same elm model and texture are used throughout. The extra detail fades away by six metres.

Before | After
--- | ---
![Before](elm-close-before.png) | ![After](elm-close-after.png)

[Six seconds of synchronized river motion](./Chicago_4D_River_Light.mp4)
