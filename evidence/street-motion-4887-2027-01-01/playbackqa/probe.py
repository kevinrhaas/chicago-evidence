"""Read-only RGB comparisons of matched 864x520 WebGL renders. Python 3, Pillow, NumPy."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
root = Path(__file__).resolve().parents[1]
def read(path):
    with Image.open(path) as im:
        assert im.size == (864, 520) and im.mode in ('RGBA', 'RGB'), path
        arr = np.asarray(im)
        if arr.shape[-1] == 4:
            assert np.all(arr[:, :, 3] == 255), path
        return arr[:, :, :3].astype(np.int16)
for name, size, controls in (
    ('flagshot', 90, set(range(15))),
    ('stackqa', 77, set(range(13)) | set(range(65,77))),
    ('wheelshot', 91, {45}),
):
    folder = root/name
    rows = json.loads((folder / 'frames.json').read_text())['rows']
    assert len(rows) == size
    for side in ('before', 'after'):
        assert {p.stem for p in (folder/side).glob('*.png')} == set(map(str, range(size)))
    changed, signal, mean = [], [], []
    for i, row in enumerate(rows):
        assert row['frame'] == i
        if name == 'stackqa':
            assert row['m'] == 456+i
        imgs = [read(folder/side/f'{i}.png') for side in ('before', 'after')]
        diff = np.abs(imgs[0]-imgs[1])
        peak = diff.max(axis=2)
        changed.append(int((peak > 0).sum()))
        signal.append(int((peak >= 8).sum()))
        mean.append(diff.mean())
    matches = {i for i, n in enumerate(changed) if n==0}
    assert controls.issubset(matches), sorted(controls - matches)
    assert max(signal) > 1000
    j = int(np.argmax(signal))
    print(f'{name} | {size} pairs | all {len(controls)} expected control pairs identical | {size-len(matches)} different pairs')
    print(f'Largest area with an RGB channel difference of at least 8/255 at frame {j} = {signal[j]} pixels ({signal[j]/864/520:.2%}).')
    if matches-controls:
        print('Other identical pairs', sorted(matches-controls))
