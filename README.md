# Tokenized-stock collateral: issuers, feed publishers and lenders control different price inputs

```mermaid
flowchart LR
    accTitle: Observed stock-collateral markets
    accDescr: The November 26, 2026 inventory found 29 market keys and 45 stock-collateral routes across Ethereum, Base and Solana.
    A["23 initial market keys"] --> C["29 verified market keys"]
    B["6 supplemental market keys"] --> C
    C --> D["45 stock-collateral routes"]
```

This independent survey traces how lending markets on Ethereum, Base and Solana value tokenized stocks pledged as collateral. It follows the stock quote, the shares-per-token multiplier and the loan-token quote, then records who can change each input and which limits or delays apply.

## Results

- On 26 November 2026, the survey verified **29 market keys and 45 stock-collateral routes**. A shared borrowing pool counts once and can accept several stocks. [Inventory results](docs/RESULTS.md#verified-inventory)
- **8 of 19 Morpho markets** had observed debt below one unit of their respective USDC or USDT loan token. Aave's stock reserves share a pooled USDC debt figure. [Debt breakdown](docs/RESULTS.md#morpho-debt-size-at-the-inventory-pins)
- The sampled controls included an immediate B20 issuer-multiplier path, **2–72 hour** Morpho challenges for switching price sources and a **USD 1.04** ceiling on Aave's USDC debt quote. [Role, cap and delay summary](docs/RESULTS.md#who-can-change-the-price)

## How it works

`scripts/count_markets.py` matches issuer token identities to observed lending state and deduplicates market keys. The EVM readers and Solana decoders replay saved observations and recompute quotes from the inputs each venue uses. `scripts/check_pricing.py` joins verified collateral routes to the pricing observations.

## Run it

Use Python 3.10 or later, Node.js 22 or later, npm and GNU sha256sum. The npm install uses the public registry. From the repository root, copy the EVM reader to a task directory and run the six tests that require no historical inputs.

```bash
mkdir -p "$HOME/scratch/tokenized-collateral-paths"
evm_run=$(mktemp -d "$HOME/scratch/tokenized-collateral-paths/replay.XXXXXX")
cp scripts/evm/{package.json,package-lock.json,*.mjs} "$evm_run/"
npm ci --prefix "$evm_run" --ignore-scripts --no-audit --no-fund
python3 -m unittest discover -s scripts -p test_count_markets.py -k InventoryLogicTest -v
node --test --test-name-pattern='^(Morpho uses|V2 multiplies|session mark|reserve ratio)' "$evm_run/pricing.test.mjs"
```

With an authorized local copy of the [historical inputs](evidence/README.md) in `data/evidence/2026-11-26/`, run the full offline replay and tests. The suites contain **13 Python tests and nine Node tests**. The coverage report should give **29** for `confirmed_market_count` and **45** for `priced_route_count`.

```bash
(cd data/evidence/2026-11-26 && sha256sum -c ../../../evidence/2026-11-26/SHA256SUMS)
python3 scripts/count_markets.py
python3 scripts/count_markets.py --inventory > "$evm_run/inventory.json"
cmp data/evidence/2026-11-26/inventory.json "$evm_run/inventory.json"
python3 scripts/check_coverage.py
python3 scripts/check_coverage.py --debt-size
node "$evm_run/read.mjs" --replay > "$evm_run/baseline.json"
node "$evm_run/supplemental.mjs" --replay > "$evm_run/supplemental.json"
python3 scripts/solana_pricing.py --replay > "$evm_run/solana.json"
python3 scripts/solana_supplemental.py --replay > "$evm_run/solana-supplemental.json"
python3 scripts/check_pricing.py --evm-reader-dir "$evm_run" > "$evm_run/coverage.json"
python3 -m unittest discover -s scripts -v
node --test "$evm_run/"*.test.mjs
```

The [evidence manifest](evidence/README.md) lists the read-only recapture options and their historical limits.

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
- The market count is a dated lower bound. One observed oracle quote has unresolved internals. Some role holders, effective delays and offchain publication details remain open.
- A public checkout can run the six input-free tests. Exact historical replay requires the original captures. Fresh Solana and venue API reads observe new state.
- The readers perform state reads and local calculations. The reports describe valuation mechanisms and their controls.

## License

No license file yet

The publication scope covers this project's code and original analysis. Third-party documents, code excerpts and data snapshots remain outside that scope.

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
