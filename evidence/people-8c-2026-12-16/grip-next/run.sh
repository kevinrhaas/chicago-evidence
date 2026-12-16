#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
g="$(cd "$(dirname "$0")" && pwd)"
[ -f tools/test_riding.mjs ] || { echo "Run this from chicago/4d" >&2; exit 2; }
unset CAST LOD UNIQUE DETAIL SKIP NO_FIT DENSE SELF PAIRS WRISTS DRAWN_LEG_PX RIDING_SANITY
d="$(mktemp -d "$g/replay.XXXXXX")"
echo "Logs will be recorded in $d"
NO_FIT=1 node "$g/check.mjs" >"$d/held-control.log" 2>"$d/held-control.err"
node "$g/check.mjs" >"$d/held-final.log" 2>"$d/held-final.err"
for l in 1 2; do
  export LOD="$l"
  echo "Evaluating LOD $l"
  CAST='^(?!nelson_charles).*' node "$g/run.mjs" >"$d/bare-$l.jsonl" 2>"$d/bare-$l.err"
  WRISTS=1 node "$g/run.mjs" >"$d/wrist-$l.jsonl" 2>"$d/wrist-$l.err"
  CAST=nelson_charles SELF=1 PAIRS=1 NO_FIT=1 node "$g/run.mjs" >"$d/original-$l.jsonl" 2>"$d/original-$l.err"
  CAST=nelson_charles SELF=1 PAIRS=1 node "$g/run.mjs" >"$d/final-$l.jsonl" 2>"$d/final-$l.err"
done
python3 "$g/summarize.py" "$d" >"$d/summary.log"
cat "$d/summary.log"
