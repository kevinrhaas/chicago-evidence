# trailer-1217: source plates and new takes for the trailer recut

Exported on the Mac on 2026-12-17 from Chicago-4D-Full-Production.zip
(sha256 7b200215896e8e39a8c5c7fd2d84acabc14ced9ceadf8cdb9e7a45797657f65f, the 16 Dec review archive).

- plates/YEAR-TAKE.mp4: the 35 takes with used=True in data/takes.csv. Each is the WHOLE untouched
  JPEG sequence (YEAR/frames/TAKE/0000.jpg...) at 24 fps, ungraded, uncropped, H.264 CRF 12 slow, yuv420p, BT.709.
  Frame n of the MP4 = source frame n (zero-based), so shots.csv / timeline.csv source numbers apply directly.
- plates/original-*.mp4: the archive's original/ frame extracts (1835-moon, reel, 1871-*) encoded the same way.
  original-reel frame 0 = second 29 of the old reel.1eed3464.mp4 (add 696 to get frames in the old reel).
- original-rush/*.mp4: the seven earlier films, copied byte-for-byte.
- sheets/NAME.jpg: 4x3 contact sheet, 12 evenly spaced frames per plate.
- data/: shots, timeline, takes, keys, poses, type, ui, plates tables from the archive; reel-poster.jpg = cut/reel.jpg.
- audio/Portage.flac: lossless FLAC of the locked 100 s mix Portage.wav (48 kHz, 16-bit stereo).
- takes/: new takes shot 2026-12-17 on the Mac GPU (see takes/README.md once present).
