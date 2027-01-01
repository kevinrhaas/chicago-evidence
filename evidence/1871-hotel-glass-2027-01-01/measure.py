"""Verify the matched room captures and measure the display RGB samples described in README.md."""
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parent
Y = np.array([.2126, .7152, .0722])


def median_luma(crop):
    return np.median(crop, axis=(0, 1)) @ Y


def bowl(frame, x, y):
    glass = median_luma(frame[y-2:y+3, x-3:x+4])
    linen = median_luma(frame[y-2:y+3, x+43:x+50])
    line = frame[y-2:y+3, x-18:x+19] @ Y
    step = np.median(np.max(np.abs(np.diff(line, axis=1)), axis=1))
    return f'{glass/linen:.1%} of linen, edge step {step:.1f}'


def parquet(crop):
    luma = crop @ Y
    spread = np.ptp(np.percentile(luma, [5, 95]))
    peak = (crop.max(axis=2) == 255).mean()
    white = (crop.min(axis=2) == 255).mean()
    return f'spread {spread:.1f}, any channel at 255 {peak:.2%}, white {white:.2%}'


def measure(row):
    hotel = row['building'].split('_')[0]
    phone = row['tier'] == 'Light'
    scene = row['scene']
    frames = []
    for version in ('before', 'after'):
        path = ROOT / row[version + '_png']
        if sha256(path.read_bytes()).hexdigest() != row[version + '_sha256']:
            raise ValueError(f'Digest mismatch for {path.name}')
        with Image.open(path) as im:
            if im.size != (int(row['width']), int(row['height'])):
                raise ValueError(f'Size mismatch for {path.name}')
            frames.append(np.asarray(im.convert('RGB')))
    label = f"{hotel} {row['tier']} {scene}"
    if scene == 'setting' and hotel in ('palmer', 'sherman'):
        x, y = (256, 457) if phone else (701, 475)
        y += 15 if hotel == 'sherman' else 0
        print(label, ' -> '.join(bowl(a, x, y) for a in frames))
    if scene == 'setting' and hotel == 'tremont':
        left, top, right, bottom = (140, 173, 205, 226) if phone else (584, 177, 651, 232)
        changed = np.any(frames[0][top:bottom, left:right] != frames[1][top:bottom, left:right], axis=2)
        print(label, f'{changed.sum()} of {changed.size} bottle sample pixels changed')
    if hotel == 'palmer' and scene == 'off':
        left, top, right, bottom = (92, 371, 298, 390) if phone else (534, 380, 746, 400)
        print(label, 'skirting', ' -> '.join(f'{(a[top:bottom, left:right] @ Y).mean():.1f}' for a in frames))
    if hotel == 'palmer' and scene == 'noon':
        left, top, right, bottom = (90, 446, 280, 706) if phone else (528, 456, 723, 729)
        print(label, ' -> '.join(parquet(a[top:bottom, left:right]) for a in frames))


if __name__ == '__main__':
    with (ROOT / 'views.csv').open(newline='', encoding='utf-8') as source:
        rows = list(csv.DictReader(source))
    if len(rows) != 36 or len({(r['building'], r['tier'], r['scene']) for r in rows}) != 36:
        raise ValueError('Expected all 36 room comparisons')
    for row in rows:
        measure(row)
    print('Verified dimensions and SHA-256 for 72 room images')
