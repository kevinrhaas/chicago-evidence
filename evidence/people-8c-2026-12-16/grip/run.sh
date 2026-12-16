#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Run with chicago/4d as the current working directory, using Node 22.
set -eu
g="$(cd "$(dirname "$0")" && pwd)"
[ -f tools/test_riding.mjs ] || { echo 'Run from chicago/4d' >&2; exit 1; }
unset CAST LOD DETAIL DENSE DRAWN_LEG_PX RIDING_SANITY
echo 'H21 baseline, expected to trip the additional hand check'
code=0
node "$g/check.mjs" --baseline || code=$?
[ "$code" -eq 2 ] || { echo "Unexpected baseline status $code" >&2; exit 1; }
echo 'H21 standard rider with all original assertions'
node "$g/check.mjs"
echo 'H21 coarse rider, hand checks only. See README for the separate H26 dress failure.'
LOD=2 node "$g/check.mjs" --hands
