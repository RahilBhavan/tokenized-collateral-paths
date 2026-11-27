# 25 of 45 tokenized-stock lending routes pass through the stock price

How does a published equity quote become a tokenized stock’s collateral price, including any wrapper conversion, issuer multiplier or debt quote? Who can change each input, are price jumps capped, and what timelocks apply?

**25 of 45 routes passed through the selected feed’s valid stock price on ordinary updates.** Another 15 added a lending-side stock-price rule, four bounded only the stock-to-debt price ratio, and one route was unresolved. No lending-layer waiting period for ordinary stock-price moves was verified. [Route classes](docs/RESULTS.md#where-the-rules-apply)

Feed publishers such as Chainlink and Pyth supply prices upstream. Issuers such as Coinbase, Ondo and Backed set the applicable shares-per-token adjustments. [Change authority and delays](docs/RESULTS.md#who-can-change-the-price)

Nine Kamino routes tie their stock price to a Chainlink-based reference that moves with the market. Kamino also tested spot prices against time-weighted averages at **2–5%** deviation thresholds and applied absolute price bands, including **USD 10–30** for GLXY. [Reserve validation](docs/SOLANA-PRICING.md#reserve-marks-usdc-inputs-and-change-controls)

```mermaid
flowchart LR
    accTitle: Observed stock-collateral markets
    accDescr: The November 26, 2026 inventory found 29 market keys and 45 stock-collateral routes across Ethereum, Base and Solana.
    A["23 initial market keys"] --> C["29 verified market keys"]
    B["6 supplemental market keys"] --> C
    C --> D["45 stock-collateral routes"]
```

B20 is Base's token standard for Coinbase stock certificates in this sample. Its multiplier represents the shares per token. A selector chooses between two feeds.

## Results

The 26 November 2026 survey verified **29 market keys and 45 stock-collateral routes** across Ethereum, Base and Solana. It counted each shared borrower pool once. **15 of 29** keys reached 100 units in their measured debt asset, including six keys measured using pooled debt.

| Venue | Keys | At least 100 | Debt basis |
| --- | ---: | ---: | --- |
| Morpho Blue, Ethereum and Base | 16 | 5 | Stored borrow assets by isolated market |
| Morpho Midnight, Base | 3 | 0 | Repayment units of observed positions with stock collateral |
| Aave MAG7, Base | 1 | 1 | **8.27 million USDC** of pooled Spoke debt with stock-only collateral eligibility |
| Kamino, Solana | 5 | 5 | Active stablecoin reserve debt per pool |
| Jupiter Lend, Solana | 4 | 4 | API borrow totals per stock/debt vault |

Eight Morpho keys were below one loan-token unit. Aave’s pinned reserve settings support stock-only attribution for the pool as a whole. Both Aave and Kamino debt totals leave the split by individual stock open. [Per-key amounts and measurement basis](docs/RESULTS.md#debt-size-by-venue)

In the sampled controls, Base documents a deprecated immediate B20 setter for emergency overrides, the Morpho selectors use **2–72 hour** challenges for switching feeds, and Aave caps its USDC debt quote at **USD 1.04**. [Change authority and delays](docs/RESULTS.md#who-can-change-the-price)

## Prior art and what this adds

Aave assesses its B20 listings. Chainlink describes equity-feed methods for Coinbase and Ondo. Steakhouse and Kamino document their oracle components. [Aave](https://governance.aave.com/t/coinbase-b20-equities-on-base-assessments/25690) · [Coinbase feed](https://docs.chain.link/data-feeds/tokenized-equity-feeds/coinbase) · [Ondo feed](https://docs.chain.link/data-feeds/tokenized-equity-feeds/ondo) · [MetaOracle](https://www.steakhouse.financial/docs/products/infrastructure/metaoracle) · [Kamino Scope](docs/SOURCES.md#solana-pricing-and-change-controls)

Galaxy examined the Ostium incident. RWA.xyz tracks tokenized assets and market metrics. This survey connects the dated inventory to valuation paths, control classes and debt measures across venues. [Galaxy](https://www.galaxy.com/insights/research/ostium-left-an-opening-for-exploiters-and-24m-went-out-the-door) · [RWA.xyz](https://app.rwa.xyz/) · [Results](docs/RESULTS.md#prior-art-and-what-this-adds)

## How it works

`scripts/count_markets.py` matches issuer token identities to observed lending state and deduplicates market keys. The EVM readers and Solana decoders replay saved observations and recompute quotes from the inputs each venue uses. `scripts/check_pricing.py` joins verified collateral routes to the pricing observations.

## Run it

Use Python 3.10 or later. Run from the repository root. A clean checkout re-checks the arithmetic of the published counts and can independently make eight pinned Base view calls that check nine response fields.

| Verification | What it covers |
| --- | --- |
| Pinned Base RPC re-read | MAG7 NVDAc/USD **151.53047041**, USDC/USD **0.99987619**, the direct Morpho Blue NVDAc quote (**151.53047041 USDC** after unit conversion), MAG7 debt **8,272,284.261566 USDC**, and the Base DAO Level 1 queue delay **86,400 s**. Three more calls check the MAG7 reserve count **9**, reserve 7’s Base USDC address and latest dynamic key **0**, and its key-0 collateral factor **0 bps**. The remaining eight reserve identities come from the documented enumeration. [MAG7 state and source](docs/SOURCES.md#round-2-mag7-collateral-attribution) |
| Arithmetic over published aggregates | Market and route counts, control classes, debt-size bins and the NVDAc cross-quote difference. |
| Exact historical replay with authorized inputs | Issuer matching, market discovery, historical Solana account bytes and dated venue and API captures. |

```bash
python3 scripts/rebuild_public.py --status
python3 scripts/rebuild_public.py --fetch
python3 -m unittest discover -s scripts -v
```

Expect **29 markets, 45 routes, 15 keys at the 100-unit floor**, and an Aave-derived NVDAc quote about **1.24 bps** above the sampled direct Morpho quote. The fetch needs public archive RPC access. By default, Python and Node skip fixture tests explicitly when the ignored historical-input directory is absent. Missing or malformed fixtures in a present directory fail the affected tests. For Node setup, use the dependency installation below, then run `node --test "$evm_run/"*.test.mjs`. Historical Solana bytes and date-specific API captures are unavailable from their current endpoints. [Public replay scope and input status](evidence/README.md)

### Exact historical replay with authorized local inputs

Put the [historical inputs](evidence/README.md) in `data/evidence/2026-11-26/`. Use Node.js 22 or later, npm and GNU sha256sum in addition to Python. The EVM dependencies install from the registry. Strict mode requires fixtures in both suites. The Node tests and EVM replay resolve inputs from the working directory, so run from the repository root. The full suites run **27 Python tests and 10 Node tests**. Verify every input checksum before replaying.

```bash
mkdir -p "$HOME/scratch/tokenized-collateral-paths"
evm_run=$(mktemp -d "$HOME/scratch/tokenized-collateral-paths/replay.XXXXXX")
cp scripts/evm/{package.json,package-lock.json,*.mjs} "$evm_run/"
npm ci --prefix "$evm_run" --ignore-scripts --no-audit --no-fund
```

```bash
(
  set -e
  (cd data/evidence/2026-11-26 && sha256sum -c ../../../evidence/2026-11-26/SHA256SUMS)
  python3 scripts/count_markets.py
  python3 scripts/count_markets.py --inventory > "$evm_run/inventory.json"
  cmp data/evidence/2026-11-26/inventory.json "$evm_run/inventory.json"
  python3 scripts/check_coverage.py
  python3 scripts/check_coverage.py --debt-size > "$evm_run/debt.json"
  node "$evm_run/read.mjs" --replay > "$evm_run/baseline.json"
  node "$evm_run/supplemental.mjs" --replay > "$evm_run/supplemental.json"
  python3 scripts/solana_pricing.py --replay > "$evm_run/solana.json"
  python3 scripts/solana_supplemental.py --replay > "$evm_run/solana-supplemental.json"
  python3 scripts/check_pricing.py --evm-reader-dir "$evm_run" > "$evm_run/coverage.json"
  python3 scripts/rebuild_public.py --compare-private "$evm_run/debt.json" "$evm_run/coverage.json"
  REQUIRE_HISTORICAL_INPUTS=1 python3 -m unittest discover -s scripts -v
  REQUIRE_HISTORICAL_INPUTS=1 node --test "$evm_run/"*.test.mjs
)
```

An optional archive spot check uses jq and either Foundry cast or curl. The helper compares only a successful call present in the saved snapshot. [Spot-check command and recapture limits](evidence/README.md)

## Repository layout

- `docs/` contains the method, results, price-path diagrams and source register.
- `evidence/` contains provenance and hashes of the original inputs.
- `posts/` contains editorial drafts with source links.
- `scripts/` contains the read-only readers, replay checks and tests.

## Documentation

- [Results](docs/RESULTS.md) reports market coverage, debt and pricing controls.
- [Method](docs/METHOD.md) describes the inclusion rules, pins and arithmetic.
- [EVM controls](docs/EVM-TRUST.md) and [pattern diagrams](docs/EVM-PATTERNS.md) trace the EVM price paths.
- [Solana pricing](docs/SOLANA-PRICING.md) traces reserve marks, caches and governance inputs.
- [Documentation index](docs/README.md) links to the source, decision and review records.

## Sources

The survey uses issuer and protocol documentation, public APIs, deployed source references and keyless chain reads gathered on 26 November 2026 UTC. The [source register](docs/SOURCES.md) maps claims to sources. The [provenance register](evidence/2026-11-26/provenance.json) records source URLs, access dates and SHA-256 hashes for the original inputs.

## Scope and limits

- Independent research. The project has no affiliation with the issuers, protocols or data providers studied.
- The market count is a dated lower bound. One observed oracle quote has unresolved internals. Contract reads establish settings at the pin. Published governance procedures describe institutional controls. Effective caller delays, unpublished approvals and real-world enforcement remain open where the available evidence stops at a role or procedure.
- The public replay recomputes arithmetic over published aggregates and independently retrieves selected Base observations. Exact market discovery and all-route replay require the original captures. Fresh Solana and venue API reads observe new state.
- The readers perform state reads and local calculations. The reports describe valuation mechanisms and their controls.

## License

The project code is licensed under the [MIT License](LICENSE). The license covers project code only. Third-party data, filings and referenced code remain subject to their respective terms.

[Public repository](https://github.com/RahilBhavan/tokenized-collateral-paths)

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
