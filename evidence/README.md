# Evidence manifest

The [provenance register](2026-11-26/provenance.json) identifies each original input by access date, source URLs and SHA-256. It retains upstream source digests where the capture recorded them. The matching [SHA256SUMS](2026-11-26/SHA256SUMS) covers 23 original files, including the project-generated inventory. The public tree carries the manifest and the study's independently authored tables. Historical replay requires the original input files in the ignored `data/evidence/2026-11-26/` directory.

## Public replay from a clean checkout

- `python3 scripts/rebuild_public.py --status` recomputes headline totals and NVDAc quote arithmetic from [authored analytical aggregates](2026-11-26/analysis.json). It lists each of the 23 original files, access dates, origins, digests and availability for exact replay. The cohort counts and debt bins are derived findings. They cannot independently rerun issuer matching, market discovery or historical decoding. [Dated findings and primary references](../docs/RESULTS.md)
- `python3 scripts/rebuild_public.py --fetch` makes one block lookup and five fixed view calls to the keyless Base archive endpoint. It checks the block number, hash and timestamp and SHA-256 of each selected integer in decimal ASCII without a newline. This checks the two MAG7 oracle legs, MAG7 reserve debt, the direct Blue oracle price and the Aave Base Level 1 payload delay. The report goes to stdout with the observation and retrieval times. The checksum and origin for each normalized observation are in the [fetch manifest](2026-11-26/public-fetch.json). A changed response or unavailable archive fails the fetch.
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
