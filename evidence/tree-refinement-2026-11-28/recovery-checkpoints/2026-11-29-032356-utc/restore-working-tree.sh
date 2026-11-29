#!/usr/bin/env bash
set -euo pipefail
checkpoint_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
recovery_destination="${1:?Pass a new, nonexistent checkout directory}"
test ! -e "$recovery_destination"
git clone --filter=blob:none --no-checkout https://github.com/kevinrhaas/chicago.git "$recovery_destination"
git -C "$recovery_destination" fetch origin e16b16d95772db1b06b5a3346b63c0b7540a7466 972d9bfbb3a6a09f1ece595659925252ff8de44c
git -C "$recovery_destination" switch -c recovery/pr-2443 e16b16d95772db1b06b5a3346b63c0b7540a7466
(cd "$recovery_destination" && bash chicago/4d/tools/setup-merge-drivers.sh)
if ! git -C "$recovery_destination" merge --no-commit --no-ff 972d9bfbb3a6a09f1ece595659925252ff8de44c; then
  test -f "$recovery_destination/.git/MERGE_HEAD"
fi
git -C "$recovery_destination" index-pack --strict --stdin < "$checkpoint_dir/git-tree/working-integration.pack"
git -C "$recovery_destination" read-tree --reset -u 9f5d54b7edd6bc790053ffc76a0847e2b0606a3b
git -C "$recovery_destination" update-ref refs/remotes/origin/dev 972d9bfbb3a6a09f1ece595659925252ff8de44c
git -C "$recovery_destination" diff --cached --quiet 9f5d54b7edd6bc790053ffc76a0847e2b0606a3b
git -C "$recovery_destination" diff --quiet
test "$(git -C "$recovery_destination" rev-parse HEAD)" = e16b16d95772db1b06b5a3346b63c0b7540a7466
test "$(git -C "$recovery_destination" rev-parse MERGE_HEAD)" = 972d9bfbb3a6a09f1ece595659925252ff8de44c
printf '%s\n' 'Exact uncommitted integration restored. Complete the documented remaining gates before committing.'
