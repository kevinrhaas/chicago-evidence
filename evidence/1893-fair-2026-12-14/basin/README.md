# The Grand Basin, July 1, 1893

These views show the T-4332 study build. Once it reaches [the 1893 fair](https://dev.chicago.polecat.live/4d/dev/1893/) choose **Go to → Photos**. Search for the Republic, the Columbian Fountain or the Colonnade. The photographs open in **Inspect → Photos**. The three camera positions approximate William Henry Jackson’s views from walkable ground. The other two plates look down from elevated positions.

## Three walks

| From the north bank | South of the barge | Near the Colonnade |
| --- | --- | --- |
| ![Republic and Water Gate](final-full-0-republic.jpg) | ![Columbian Fountain](final-full-1-barge.jpg) | ![Lion Fountain](final-full-2-obelisk.jpg) |
| [Jackson’s photograph](https://commons.wikimedia.org/wiki/File:Statue_of_the_Republic,_William_Henry_Jackson,_1893_%28cropped%29.jpg) | [Jackson’s photograph](https://commons.wikimedia.org/wiki/File:MacMonnies%27_Fountain,_From_The_South,_William_Henry_Jackson,_1893.jpg) | [Jackson’s photograph](https://commons.wikimedia.org/wiki/File:View_North_and_Colennade_Obelisk,_William_Henry_Jackson,_1893.jpg) |
| ![Republic, Light](final-light-0-republic.jpg) | ![Barge, Light](final-light-1-barge.jpg) | ![Obelisk, Light](final-light-2-obelisk.jpg) |

The top row shows Full detail in a desktop viewport, 1280 × 800. The second set uses Light detail with touch emulation at 390 × 780. The simulation clock reads 9:15 a.m. The photographs use different lenses, and the Colonnade camera stood higher than a visitor.

## Over the water

Fly around the Republic to see the folds of the mantle in [plate 17](https://www.gutenberg.org/files/22847/22847-h/images/017.jpg). Look back at the barge from the lagoon and compare its semicircular basin with [plate 24](https://www.gutenberg.org/files/22847/22847-h/images/024.jpg).

![The barge from the side, with Electricity across the water](near-full-1-statuary.jpg)

| The oars and the raised throne | The carved stern |
| --- | --- |
| ![Oars, shields and support](near-full-6-crew.jpg) | ![The stern of Columbia](close-full-0-inscription.jpg) |
| ![Lion troughs and eagles](near-full-7-shaft.jpg) | ![The tablet between the lions](near-full-3-panels.jpg) |

## What the photographs changed

These are direct app captures from matching elevated cameras. Earlier views came from the previous Court build. Wind, clouds, and other parts of the grounds can differ between builds.

| Earlier | Revised |
| --- | --- |
| ![Earlier The raised hand and eagle](before-full-7-statue.jpg) | ![Revised The raised hand and eagle](final-full-7-statue.jpg) |
| ![Earlier The gathered mantle](before-full-4-mantle.jpg) | ![Revised The gathered mantle](final-full-4-mantle.jpg) |
| ![Earlier Manufactures clerestory](before-full-9-clerestory.jpg) | ![Revised Manufactures clerestory](final-full-9-clerestory.jpg) |
| ![Earlier Administration dome](before-full-11-dome.jpg) | ![Revised Administration dome](final-full-11-dome.jpg) |

[Engineering News, September 1, 1892](https://archive.org/details/sim_enr_1892-09-01_28_36/page/n1/mode/1up) reports a 236 ft 6 in roof on Manufactures. Its sections and two photo comparisons support the lower ridge. Plate 21 still puts the eaves about 40 pixels lower in a 2,000-pixel crop. The Administration dome keeps the guide’s 120 feet measured across the flat faces. The extent of the neck and the skirt remains approximate.

See the [five archived photographs](https://github.com/kevinrhaas/chicago-images/pull/28).

## Reusing the human model for the rowers

The figures below are isolated renders of the same fountain mesh in a small Three.js scene. Each pair has the same camera and light. The fair screenshots above show the earlier arms and heads.

| Earlier | Revised |
| --- | --- |
| ![Earlier faces and shoulders](earlier-bow.jpg) | ![Faces from the neutral model](columbian-fountain-1893-bow.jpg) |
| ![Earlier elbows and grips](earlier-bank.jpg) | ![Bent arms with the same lengths](columbian-fountain-1893-bank.jpg) |
| ![Earlier reach from above](earlier-high.jpg) | ![Reach from above after fitting both hands](columbian-fountain-1893-high.jpg) |

In the earlier version, one arm was 43–50% longer than the other when measured along the bend from shoulder to grip. The revised figures use the same measurements for both arms from the project's CC0 adult female model. We kept both hands fixed on each oar. All 16 elbows can reach, with 54–93° of flexion. Facial profiles use slices from the same neutral model.

The [south photograph](https://commons.wikimedia.org/wiki/File:MacMonnies%27_Fountain,_From_The_South,_William_Henry_Jackson,_1893.jpg) guides placement. Expressions, hair and the exact direction of each elbow are interpretations. The hands still simplify the fingers into a single grip. The horse study is separate and these views retain the earlier horses.

## Can the horses use the same approach?

The Peristyle has six horses. The two that turn away from the centre are a useful first comparison because their head angles affect the skyline. For the fountain, the head, neck and forelegs are the useful parts. The sea horses keep their sculpted tails.

A test used the low-detail body of the existing horse model, credited to sevketkabatas and antemeossa under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Ten samples of the trot and two head turns gave twelve static poses. Each body had 1,174 triangles, with no collapsed faces. These views contain no replacement horse geometry.

The trial ears reached 4.7 m against 5.9 m on the existing group. One supporting hoof could float about 2 cm. The next comparison needs the Peristyle photographs for height and head angle, then checks at the feet, reins and riders. The pose test alone cannot establish the sculptor’s intended proportions.

## The revised rowers in the fair

These captures show the [T-4332 fountain](https://github.com/kevinrhaas/chicago/pull/2975) in the app at 9:15 a.m. on July 1. The local run used the revised renderer with an earlier published copy of the surrounding fair. The camera is above the water. Choose a photo stop on shore for a walking view.

| Along the oars | Facing the rowers |
| --- | --- |
| ![Rowers in Full](posed-full-0-rowers.jpg) | ![Head turns in Full](posed-full-1-faces.jpg) |
| ![Rowers in Light](posed-light-0-rowers.jpg) | ![Head turns in Light](posed-light-1-faces.jpg) |

The top pair uses Full detail in a desktop browser at 1280 × 800. The lower pair uses Light in touch emulation at 390 × 780. The narrower view crops the row. The seated figure of Columbia, the winged heralds and the sea horses retain their earlier proportions.
