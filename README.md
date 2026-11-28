# 25 of 45 tokenized-stock lending routes pass through the stock price

How does a published equity quote become a tokenized stock’s collateral price, including any wrapper conversion, issuer multiplier or debt quote? Who can change each input, are price jumps capped, and what timelocks apply?

**25 of 45 routes take the feed’s stock price as published, and we found no lender-side cap on price jumps for them.** These were 14 Morpho Blue routes on Base and Ethereum, three Morpho Midnight routes on Base, and eight Aave MAG7 routes on Base. The study found no verified lending-layer waiting period for ordinary stock-price updates. Morpho’s selector challenges govern changes to stored feed selection, and a reverting feed can trigger immediate read fallback. Upstream feed and issuer changes have their own rules. Another 15 routes applied a stock-price rule, four bounded only the stock-to-debt price ratio, and one Base NVDAc route’s cap and delay remain unresolved. [Route classes](docs/RESULTS.md#where-the-rules-apply) · [Change authority and delays](docs/RESULTS.md#who-can-change-the-price)

Feed publishers such as Chainlink and Pyth supply prices upstream. Issuers such as Coinbase, Ondo and Backed set the applicable shares-per-token adjustments. [Change authority and delays](docs/RESULTS.md#who-can-change-the-price)

Nine Kamino routes tie their stock price to a Chainlink-based reference that moves with the market. Kamino also tested spot prices against time-weighted averages at **2–5%** deviation thresholds and applied absolute price bands, including **USD 10–30** for GLXY. [Reserve validation](docs/SOLANA-PRICING.md#reserve-marks-usdc-inputs-and-change-controls)

In the sampled direct Morpho Blue path on Base, the published feed already includes the Coinbase B20 shares-per-token multiplier. The adapter uses that token price once and assumes one USDC is worth one USD. Other routes can use a separately priced debt asset or a different source for the multiplier. [Pricing patterns](docs/EVM-PATTERNS.md#evm-collateral-pricing-patterns) · [Solana pricing](docs/SOLANA-PRICING.md)

```mermaid
flowchart LR
    accTitle: A direct Morpho Blue price path on Base
    accDescr: The feed incorporates the issuer multiplier once. Morpho uses that published token price and assumes one dollar per USDC.
    A["Equity price in USD per share"] --> C["Published USD per token"]
    B["B20 shares per token"] --> C
    C --> D["Morpho V2 quote in USDC per token"]
```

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

Of the **15 qualifying keys**, six passed through the stock feed, five applied a stock-price rule and four bounded only the pair ratio. The tabulation separates USDC, PYUSD and JupUSD and counts pooled keys once. [Debt by loan asset and stock-price control](docs/RESULTS.md#debt-by-loan-asset-and-stock-price-control)

In the sampled controls, Base documents a deprecated immediate B20 setter for emergency overrides, the Morpho selectors use **2–72 hour** challenges for switching feeds, Aave caps its USDC debt quote at **USD 1.04**, and Aave’s AccessManager adds no target or role-grant delay on the price-source selector (**0 s** each). [Change authority and delays](docs/RESULTS.md#who-can-change-the-price)

## Prior art and what this adds

Aave assesses its B20 listings. Chainlink describes equity-feed methods for Coinbase and Ondo. Steakhouse and Kamino document their oracle components. [Aave](https://governance.aave.com/t/coinbase-b20-equities-on-base-assessments/25690) · [Coinbase feed](https://docs.chain.link/data-feeds/tokenized-equity-feeds/coinbase) · [Ondo feed](https://docs.chain.link/data-feeds/tokenized-equity-feeds/ondo) · [MetaOracle](https://www.steakhouse.financial/docs/products/infrastructure/metaoracle) · [Kamino Scope](docs/SOURCES.md#solana-pricing-and-change-controls)

Galaxy examined the Ostium incident. RWA.xyz tracks tokenized assets and market metrics. This survey connects the dated inventory to valuation paths, control classes and debt measures across venues. [Galaxy](https://www.galaxy.com/insights/research/ostium-left-an-opening-for-exploiters-and-24m-went-out-the-door) · [RWA.xyz](https://app.rwa.xyz/) · [Results](docs/RESULTS.md#prior-art-and-what-this-adds)

## How it works

`scripts/count_markets.py` matches issuer token identities to observed lending state and deduplicates market keys. The EVM readers and Solana decoders replay saved observations and recompute quotes from the inputs each venue uses. `scripts/check_pricing.py` joins verified collateral routes to the pricing observations.

## Run it

Use Python 3.10 or later. Run from the repository root. A clean checkout re-checks the arithmetic of the published counts and can independently make fifteen pinned Base view calls that check sixteen response fields.

| Verification | What it covers |
| --- | --- |
| Pinned Base RPC re-read | MAG7 NVDAc/USD **151.53047041**, USDC/USD **0.99987619**, the direct Morpho Blue NVDAc quote (**151.53047041 USDC** after unit conversion), MAG7 debt **8,272,284.261566 USDC**, and the Base DAO Level 1 queue delay **86,400 s**. Three more calls check the MAG7 reserve count **9**, reserve 7’s Base USDC address and latest dynamic key **0**, and its key-0 collateral factor **0 bps**. Seven more calls read the Aave AccessManager that governs the price-source selector: the Spoke and its configurator name the same AccessManager, the price-source update selector maps to role **400** (admin role **0**), the configurator’s admin delay is **0 s**, it is not closed, and role 400’s grant delay is **0 s**. [AccessManager reads](docs/RESULTS.md#accessmanager-delays-at-the-pin) The remaining eight reserve identities come from the documented enumeration. [MAG7 state and source](docs/SOURCES.md#round-2-mag7-collateral-attribution) |
| Arithmetic over published aggregates | Market and route counts, control classes, debt-size bins, the debt cross-tab’s reconciliation to the 100-unit floor and the NVDAc cross-quote difference. |
| Exact historical replay with authorized inputs | Issuer matching, market discovery, historical Solana account bytes and dated venue and API captures. |

```bash
python3 scripts/rebuild_public.py --status
python3 scripts/rebuild_public.py --fetch
python3 -m unittest discover -s scripts -v
```

Expect **29 markets, 45 routes, 15 keys at the 100-unit floor**, and an Aave-derived NVDAc quote about **1.24 bps** above the sampled direct Morpho quote. The fetch needs public archive RPC access. With the ignored historical-input directory absent, Python reports **24 passes and 17 skips** and Node reports **five passes and five skips**. Strict mode fails with a missing historical inputs diagnostic. Missing or malformed fixtures in a present directory fail the affected tests in either mode. For Node setup, use the dependency installation below, then run `node --test "$evm_run/"*.test.mjs`. Historical Solana bytes and date-specific API captures are unavailable from their current endpoints. [Public replay scope and input status](evidence/README.md)

### Exact historical replay with authorized local inputs

Put the [historical inputs](evidence/README.md) in `data/evidence/2026-11-26/`. Use Node.js 22 or later, npm and GNU sha256sum in addition to Python. The EVM dependencies install from the registry. Strict mode requires fixtures in both suites. The Node tests and EVM replay resolve inputs from the working directory, so run from the repository root. The full suites run **41 Python tests and 10 Node tests**. Verify every input checksum before replaying. The local comparison joins the debt and pricing reports to reproduce the published cross-tab.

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

## Roadmap

Where this study goes next and what each step needs: [ROADMAP.md](ROADMAP.md).
