# T-4295 (People H09) — head fit, second pass, 2026-12-24

Branch `claude/project-thread-jo9qjr` of kevinrhaas/chicago, on top of the first pass (PR 3255).

## What was found
- **The reader's `subnasale` was held to the wrong vertex.** `fit_portrait_face.py landmarks()['subnasale']`
  is the hollow of the lip under the nose (MediaPipe's point 164). Readers, and MediaPipe's point 2,
  mark the foot of the columella, about 3 mm higher. Signed residuals over the 25 hand-marked
  portraits (`signed.py`): subnasale median +1.9 % of head width up the face, 20 of 25 positive; no
  other landmark is biased. The correspondence table puts MediaPipe's point 2 on vertex 317, which is
  also the midline profile's own corner between the columella and the lip.
- **Four chin marks sat off the chin**: Shortall and McKinlock (heads turned 30 to 40 degrees, the
  marks placed under the nasion instead of on the turned midline), Kimball (three-quarter profile,
  mark under the jaw; his subnasale sat in the moustache) and Lowden (1 cm off the midline).
- **Wider priors are not the answer** (`exp.py`): four times the prior brings more chins inside 3 %
  but drives nose depth and chin prominence, which a front picture cannot read, to the sliders' ends.
  Down-weighting the facial-hair marks moves visible features by less than 1 %. Neither was done.
- **25 of 29 person-card stills on dev were older than the photo faces**, so the cards showed a
  model the town no longer draws.

## What changed
- `fit_portrait_face.py nose_foot()`: a reader's `subnasale` mark is held to the foot of the columella.
  `landmarks()` is unchanged (the skin bakers cut at the hollow). All 25 hand-marked faces refitted.
- Marks re-read, old values under each record's `reread.was`: Shortall menton; McKinlock stomion and
  menton; Kimball subnasale and menton; Lowden menton.
- `portrait_still.mjs`: a card that leaves the hat out leaves the hat's trim out too. All 29 stills
  rendered on the new fits.
- Libraries: historical rebuilt; children rebuilt (every fit and texture byte-identical, only the
  tool hash moved); pilot's `inputs_sha256` re-pinned by hand for the same tool edit.

## Result
Front heads with every visible held feature within 3 %: 5 -> 10 of 29 (3 before the first pass).
Shortall chin 10.4 -> 1.7 %, Lowden 5.3 -> 0.7 %, McKinlock 5.4 -> 1.9 %, Kimball 6.1 -> 0.8 %;
noses inside 3 % for Martha Williamson, Billings, Nelson, Reynolds, Meeker, Pike, Shortall.

## Pictures
- `cards-1..4.jpg` — every person: portrait, the card still on dev, the new card still.
- `refits-matched.jpg` — six heads, old fit and new fit drawn by the same renderer today.
- `pullman-desktop-ba.jpg`, `pullman-phone-ba.jpg`, `shortall-phone-ba.jpg` — the person card in the
  app (1280x800; 390x780), SwiftShader, 1904, 10:30.
- `marks-fit-mediapipe-*.jpg` — reader marks (yellow), fit before this pass (red), MediaPipe (magenta).

## Limits, and what the new stills show
- Front views only; 25 of 29 heads have no profile picture. Not re-read: Frances Glessner (nasion,
  chin), Clark and Field (chins), Christine Nelson stand-in (nasion), Keith (nose tip), Mrs Field Jr,
  Buckingham and Shipman (subnasale sideways on turned heads).
- The refreshed stills are what the town draws today, and they show things this ticket did not
  change: photographed faces from monochrome halftones draw pale, Buckingham's and Otis's full beards
  are reduced to a patch on the jaw, Kimball's moustache is small and McKinlock's is a dark block.
