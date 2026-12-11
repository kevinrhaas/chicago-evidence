# analyze.py <run-dir> [<run-dir> ...] — flicker on the conductor crops, per phase.
# For each phase: frame-to-frame mean abs grey difference, % pixels changing > 12 levels, and the
# sign-reversal flicker (a pixel that goes up then down, or down then up, by min of the two steps),
# split by whether the frame drew with a fresh or a stale shadow map. Writes summary-flicker.json
# and, per phase, strip.png (8 consecutive crops, x2) and anim.gif (every grabbed frame).
import sys, json, glob, re, os
import numpy as np
from PIL import Image, ImageDraw

out = {}
for run in sys.argv[1:]:
    for fj in sorted(glob.glob(f'{run}/frames-*.json')):
        res = json.load(open(fj))
        name = res['name']; fr = res['frames']
        files = sorted(glob.glob(f'{run}/{name}/[0-9]*-f*.png'))
        if len(files) < 4: continue
        idx = [int(re.search(r'-f(\d+)\.png', f).group(1)) for f in files]
        ims = [Image.open(f).convert('RGB') for f in files]
        F = np.stack([np.asarray(im.convert('L'), dtype=np.float32) for im in ims])
        d = np.abs(F[1:] - F[:-1])
        mad = d.mean((1, 2)); frac = (d > 12).mean((1, 2)) * 100
        a = F[1:-1] - F[:-2]; b = F[2:] - F[1:-1]
        flick = np.where(np.sign(a) != np.sign(b), np.minimum(abs(a), abs(b)), 0)
        heat = flick.mean(0)
        fresh = [bool(fr[i]['fresh']) for i in idx]
        lab = ''.join('F' if x else 's' for x in fresh[1:])
        r = {'frames': len(files), 'mad': round(float(mad.mean()), 3), 'pct_gt12': round(float(frac.mean()), 3),
             'flicker_mean': round(float(heat.mean()), 3), 'flicker_p99': round(float(np.percentile(heat, 99)), 2),
             'stale_frames': int(sum(not x for x in fresh)), 'per_frame_mad': [round(float(x), 2) for x in mad[:40]], 'fresh_seq': lab[:40],
             'speed': [min(f['speed'] for f in fr), max(f['speed'] for f in fr)], 'camD': [min(f['camD'] for f in fr), max(f['camD'] for f in fr)]}
        key = f'{os.path.basename(run)}/{name}'
        out[key] = r
        print(key, json.dumps({k: v for k, v in r.items() if k not in ('per_frame_mad',)}))
        # strip of 8 consecutive crops, x2, labelled F/s
        n = min(8, len(ims)); st = max(0, len(ims) // 2 - n // 2)
        W, H = ims[0].size
        sc = max(1, int(360 / H)) if H < 360 else 1
        strip = Image.new('RGB', (W * sc * n, H * sc))
        for k in range(n):
            im = ims[st + k].resize((W * sc, H * sc), Image.NEAREST)
            ImageDraw.Draw(im).text((4, 2), ('fresh' if fresh[st + k] else 'stale') + f' #{st + k}', fill=(255, 255, 0))
            strip.paste(im, (k * W * sc, 0))
        strip.save(f'{run}/{name}/strip.png')
        big = [im.resize((W * sc, H * sc), Image.NEAREST) for im in ims]
        big[0].save(f'{run}/{name}/anim.gif', save_all=True, append_images=big[1:], duration=33, loop=0)
        h = np.clip(heat * 10, 0, 255)
        mid = np.asarray(ims[len(ims) // 2], dtype=np.float32) * .5
        mid[..., 0] = np.clip(mid[..., 0] + h, 0, 255)
        Image.fromarray(mid.astype(np.uint8)).resize((W * sc, H * sc), Image.NEAREST).save(f'{run}/{name}/heat.png')
json.dump(out, open(os.path.join(os.path.dirname(sys.argv[1].rstrip('/')), 'summary-flicker.json'), 'w'), indent=1)
