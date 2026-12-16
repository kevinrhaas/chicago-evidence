#!/bin/sh
# From chicago/4d, pass the path of this folder's run.sh to sh.
set -eu
p=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/renderers/web/js"
cp renderers/web/js/human-hair.js renderers/web/js/human-hair-dynamics.js "$tmp/renderers/web/js/"
(cd "$tmp" && git apply -p3 --whitespace=error "$p/prototype.patch")
node "$p/replay.mjs" baseline
node "$p/cards.mjs" baseline
export PROBE_OVERLAY="$tmp"
node --import "$p/preload.mjs" "$p/replay.mjs" candidate
node --import "$p/preload.mjs" "$p/cards.mjs" candidate
node --import "$p/preload.mjs" tools/test_human_hair_dynamics.mjs
node --import "$p/preload.mjs" tools/test_human_hair.mjs
node --import "$p/preload.mjs" tools/test_human_scalp_coverage.mjs
