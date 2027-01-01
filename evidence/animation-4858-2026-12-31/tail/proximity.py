"""Run after a fresh tools/diagnose.mjs capture in chicago/4d."""
import numpy as np
from scipy.spatial import cKDTree
coords = np.fromfile('coordinates.bin', 'f').reshape(78, -1, 3)
for j, label in enumerate(['new', 'old']):
    dist = np.array([cKDTree(p[-1052:]).query(p[j*732:(j+1)*732])[0] for p in coords])
    print(label, 'nearest sampled vertex pair, metres', dist.min(), 'frame', dist.argmin()//732)
