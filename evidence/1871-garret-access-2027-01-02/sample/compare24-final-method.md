# T-4950 sample check

To repeat the entire comparison with Node, supply two repository roots or two `chicago/4d` directories.

```sh
node compare24.mjs --all BEFORE AFTER > compare24-final.jsonl
node compare-shop-portals.mjs BEFORE AFTER > compare-shop-portals.jsonl
```

The baseline was `bfa7810602ef`. The final planners match `2ca8a4a39095`. Both read the same building rows, room library and kit definitions. The walk comparison uses the first 24 successful plans per template ordered by `idShare`, as in `tools/test_interiors_walk.mjs`. It checks access from the street, each room and stair, bake diagnostics and headroom. The separate shop comparison matches rooms, flight identities, rise counts, widths and exterior openings while reporting landing and internal portal changes.

The recorded comparison used Node v24.19.0 in two passes. First, all 408 pairs were generated and walked with the roof change from `ec7f861287`. The final shop change applies only to buildings with four or more shop storeys. Both versions of every sampled commercial_4, commercial_5 and commercial_6 building were generated and walked again, covering 72 pairs. The output retains 336 unaffected pairs from the first pass after checking that their sample IDs match. None of those rows selects a four-storey or taller shop form. A full rerun using the commands above needs no earlier output.

These checks use unfurnished plans. They do not establish access across the entire city or evaluate rendering quality.
