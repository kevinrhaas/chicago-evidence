# 1893 mapped routes

The two paths newly clear in both directions are West subway entrance approach from 59th Street and West subway entrance approach from 60th Street. All 17 remaining lines also stopped on the starting commit. These are results for the prescribed path, including its bends. They do not establish that the entire destination is inaccessible.

The test follows each of the 483 routes twice and checks 57 walls and landings. The command is `node tools/test_fair_routes_1893.mjs --json`. It reports its stops and then fails on the first detail level with any misses. Each detail level ran separately with the same assertions. The stop results matched in Full and Light. Coordinates are local east and north in metres.

[Baseline 8f99c5355](routedev-routes.json) · [Six changes together](app-routes.json) · [Gallery](README.md)

| District and row | Walk | First forward stop | First reverse stop |
|---|---|---|---|
| honor 44 | Implements and South Pond | 5251.02, -12064.98 | 5248.06, -12057.67 |
| honor 52 | Casino south terrace | 5249.76, -11946.32 | 5252.29, -11946.41 |
| honor 78 | Leather north crossing | 5417.14, -12134.9 | 5417.14, -12134.9 |
| honor 90 | La Rábida inlet bank | 5279.82, -12056.92 | 5281.65, -12055.31 |
| north 1 | Stony Island gate walk | 4191.72, -10588.54 | 4190.95, -10700.14 |
| north 2 | North entrance | 4190.73, -10405.19 | 4191.73, -10405.19 |
| north 15 | States at the northwest bend | 4274.12, -10524.73 | 4274.07, -10524.85 |
| north 63 | Northern pier entrance | 4570.15, -10401.8 | 4569.95, -10401.8 |
| north 80 | Great Britain walk | 4992.64, -10945 | 4992.64, -10945 |
| north 240 | Sixty-second Street approach | 4197.53, -11544.61 | 4198.67, -11552.08 |
| north 241 | Service quarter link | 4195.4, -11423.09 | 4196.4, -11423.08 |
| north 325 | Intramural 62nd Street station stair path, second platform | 4196.31, -11483.09 | 4197.31, -11483.11 |
| midway 1 | Cottage Grove entrance to the Midway | 2571.71, -11108.59 | 2572.69, -11106 |
| midway 36 | East viaduct alignment | 3769.47, -11012 | 3775.88, -11190.84 |
| midway 47 | South entrance passage at Irish Industries | 4067.13, -11187.11 | 4067.17, -11186.11 |
| midway 53 | South entrance by the bonded warehouse | 4204.7, -12618.02 | 4207.14, -12618.44 |
| midway 148 | 67th Street service walk | 5456.26, -12594.59 | 5456.26, -12594.59 |
