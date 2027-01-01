# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the matched T-4872 frame set and measure the side-on silhouette."""
from pathlib import Path
import json
from PIL import Image
import numpy as np
here=Path(__file__).resolve().parent
rows=json.loads((here/'frames.json').read_text())['rows']
assert [r['tick'] for r in rows]==[i for i in range(1,83) if i%5 in [1,2]]
for side in ['before','after']:
    edges={}
    for row in rows:
        t=row['tick']
        assert row['before']['calls']==row['after']['calls']
        assert row['before']['tris']==row['after']['tris']
        im=Image.open(here/side/f'{t}.png').convert('RGB')
        assert im.size==(864,520)
        # At each scanline, take the last foreground pixel against the light background.
        dark=np.asarray(im)[280:350,:,0]<120
        assert np.all(dark.any(axis=1)) and not dark[:,-1].any()
        edges[t]=np.median(863-dark[:,::-1].argmax(axis=1))
    short=[abs(r[side]['step_mm']) for r in rows if r['tick']%5==2 and 31<=r['tick']<=62]
    print(f"{side}: 34 frames. Max absolute 1/120 s hem step in test window: {max(short):.4f} mm.")
    print(f"  Ticks 41 → 42, pixel edge {edges[41]:.1f} → {edges[42]:.1f}, delta {edges[42]-edges[41]:.1f} px.")
    if side=='before':
        assert max(short)>10 and edges[42]-edges[41]>10
    else:
        assert max(short)<1 and abs(edges[42]-edges[41])<3
