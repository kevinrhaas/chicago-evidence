#!/usr/bin/env bash
set -u
photo_source=${1:?Pass source 4d directory}
photo_site=${2:?Pass frozen site root}
photo_tree=${3:?Pass exact candidate tree}
photo_out=work/t3932-photo-ui/qa/output-r5-phone-face
if [[ -e "$photo_out" ]]; then
  printf '%s\n' "Refusing to overwrite existing R5 output: $photo_out" >&2
  exit 2
fi
mkdir -p "$photo_out"
"${PHOTO_QA_NODE:-node}" work/t3932-photo-ui/qa/phone-ui-face-r5.mjs \
  "source=$photo_source" "site=$photo_site" "tree=$photo_tree" "out=$photo_out" \
  > work/t3932-photo-ui/qa/native-app-r5-phone-face.log 2>&1
photo_exit=$?
printf '{"node_exit_code":%s}\n' "$photo_exit" > "$photo_out/exit-status.json"
exit "$photo_exit"
