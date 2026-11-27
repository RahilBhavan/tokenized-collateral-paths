# Evidence manifest

The [provenance register](2026-11-26/provenance.json) identifies each original input by access date, source URLs and SHA-256. It retains upstream source digests where the capture recorded them. The matching [SHA256SUMS](2026-11-26/SHA256SUMS) covers 23 original files, including the project-generated inventory. The public tree carries the manifest and the study's independently authored tables. Historical replay requires the original input files in the ignored `data/evidence/2026-11-26/` directory.

| Input group | Replay or recapture |
| --- | --- |
| Inventory, issuer mappings and venue API observations | Rebuild the inventory from the saved inputs with `python3 scripts/count_markets.py --inventory`. Use the [source register](../docs/SOURCES.md) for the original endpoints and the [method](../docs/METHOD.md) for the query scope. A fresh API response is a new observation. |
| Baseline and supplemental EVM pricing | The [EVM readers](../scripts/evm/) implement `--capture` at the recorded block anchors using keyless archive RPC. The same readers support offline replay. Other eligibility captures require the corresponding original bytes for exact replay. |
| Solana account batches and Jupiter quotes | The [baseline reader](../scripts/solana_pricing.py) implements `--capture` and `--capture-api`. The [supplemental reader](../scripts/solana_supplemental.py) implements `--capture`. Solana recapture reads a new finalized slot and requires the saved cohort inputs. Jupiter recapture reads a new API observation. |
| Deployed source references and provider catalog | Use the URLs, dates and available upstream digests recorded in the manifest. A source revision or current catalog cannot substitute for a missing historical response. |

For an authorized local copy of the exact historical inputs, copy the files into the ignored directory and run `(cd data/evidence/2026-11-26 && sha256sum -c ../../../evidence/2026-11-26/SHA256SUMS)` from the repository root. Follow the [replay commands](../README.md#run-it) after all hashes match.
