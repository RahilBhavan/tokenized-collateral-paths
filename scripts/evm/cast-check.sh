#!/usr/bin/env bash
set -euo pipefail

# Compare a saved successful view response with an independent Foundry read.
# Run from the repository root with Foundry cast and jq on PATH.
if [[ $# != 3 || ! $2 =~ ^0x[0-9a-fA-F]{40}$ || ! $3 =~ ^0x([0-9a-fA-F]{2}){4,}$ ]]; then
  echo 'Usage: scripts/evm/cast-check.sh <1|8453|regularSession> <target> <calldata>' >&2
  exit 2
fi

case "$1" in
  1|8453) selection='.chains[$chain]' ;;
  regularSession) selection='.regularSession' ;;
  *) echo 'Choose 1, 8453 or regularSession' >&2; exit 2 ;;
esac

snapshot='data/evidence/2026-11-26/evm-pricing-rpc.json'
entry=$(jq -ce --arg chain "$1" "$selection" "$snapshot")
endpoint=$(jq -r .endpoint <<<"$entry")
block=$(jq -r .anchor.number <<<"$entry")
hash=$(jq -r .anchor.hash <<<"$entry")
call=$(jq -cn --arg to "${2,,}" --arg data "${3,,}" '{ $to, $data }')
expected=$(jq -er --arg key "${2,,}/${3,,}" '.calls[$key].result' <<<"$entry") || {
  echo 'The snapshot has no successful response for that call' >&2
  exit 2
}

actual_hash=$(cast rpc --rpc-url "$endpoint" eth_getBlockByNumber "$block" false | jq -er .hash)
[[ "$actual_hash" == "$hash" ]] || { echo 'Pinned block hash differs' >&2; exit 1; }
actual=$(cast rpc --rpc-url "$endpoint" --raw eth_call "$(jq -cn --argjson call "$call" --arg block "$block" '[$call, $block]')" | jq -er .)
[[ "$actual" == "$expected" ]] || { echo 'Pinned response differs' >&2; exit 1; }
printf '%s\n' "$actual"
