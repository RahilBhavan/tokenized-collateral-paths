# Evidence manifest

The public checkout includes the study’s authored aggregates, a Base RPC fetch manifest and provenance for 23 historical inputs. The [provenance register](2026-11-26/provenance.json) lists access dates, source URLs and hashes. For an exact replay, validate authorized local inputs with [SHA256SUMS](2026-11-26/SHA256SUMS).

## Public replay from a clean checkout

- `python3 scripts/rebuild_public.py --status` recomputes headline totals and NVDAc quote arithmetic from [authored analytical aggregates](2026-11-26/analysis.json). It also checks that the loan-asset and stock-price-class cross-tab reconciles to the published 100-unit debt floor. It lists each of the 23 original files, access dates, origins, digests and availability for exact replay. Issuer matching, market discovery, historical decoding and rederivation of the cross-tab cells require the authorized replay. [Dated findings and primary references](../docs/RESULTS.md)
- `python3 scripts/rebuild_public.py --fetch` makes one block lookup and fifteen fixed view calls to the keyless Base archive endpoint. It checks the block number, hash and timestamp and SHA-256 of sixteen selected ABI words serialized as decimal integers without a newline. The calls cover the two MAG7 oracle legs, MAG7 reserve debt, the direct Blue oracle price, the Aave Base Level 1 payload delay, MAG7 reserve count, reserve 7’s underlying address and latest dynamic key, the key-0 collateral factor, the Spoke’s and its configurator’s AccessManager (`authority()`), and that AccessManager’s `getTargetAdminDelay` and `isTargetClosed` for the configurator, `getRoleGrantDelay(400)`, `getTargetFunctionRole` for the price-source update selector `0x7f1e3675` (400) and `getRoleAdmin(400)` (0). Addresses are reported as unsigned integers; the fetch fails if the Spoke and configurator name different authorities. The report goes to stdout with the observation and retrieval times. A mismatch on a checked word or an unavailable archive fails the fetch. [Fetch manifest](2026-11-26/public-fetch.json) · [Full reserve enumeration and attribution](../docs/SOURCES.md#round-2-mag7-collateral-attribution)
- **Unavailable for exact public replay.** The historical Solana account bytes and date-specific provider/API projections do not have an established keyless historical retrieval source. Today's endpoint responses are new observations. The removed exact historical capture files remain unavailable through the public replay. The manifests record origins and digests without restoring snapshots. Existing EVM capture commands can reread additional block-pinned state once the corresponding locally authorized cohort and source-map inputs are available.

## Exact offline replay and optional recapture

| Input group | Replay or recapture |
| --- | --- |
| Inventory, issuer mappings and venue API observations | Rebuild the inventory from the saved inputs with `python3 scripts/count_markets.py --inventory`. Use the [source register](../docs/SOURCES.md) for the original endpoints and the [method](../docs/METHOD.md) for the query scope. A fresh API response is a new observation. |
| Baseline and supplemental EVM pricing | The [EVM readers](../scripts/evm/) implement `--capture` at the recorded block anchors using keyless archive RPC. The same readers support offline replay. Other eligibility captures require the corresponding original bytes for exact replay. |
| Solana account batches and Jupiter quotes | The [baseline reader](../scripts/solana_pricing.py) implements `--capture` and `--capture-api`. The [supplemental reader](../scripts/solana_supplemental.py) implements `--capture`. Solana recapture reads a new finalized slot and requires the saved cohort inputs. Jupiter recapture reads a new API observation. |
| Deployed source references and provider catalog | Use the URLs, dates and available upstream digests recorded in the manifest. A source revision or current catalog cannot substitute for a missing historical response. |

For an authorized local copy of the exact historical inputs, copy the files into the ignored directory and run `(cd data/evidence/2026-11-26 && sha256sum -c ../../../evidence/2026-11-26/SHA256SUMS)` from the repository root. Follow the [replay commands](../README.md#run-it) after all hashes match.


For a Foundry or curl-based check of the saved Aftermarket regular-session `price()` response, use the following from the repository root with the authorized inputs. The helper requires jq.

```bash
bash scripts/evm/cast-check.sh regularSession 0x1e2b20b4703f97710c2600ea73179c6cd1e00b02 0xa035b1fe
```
