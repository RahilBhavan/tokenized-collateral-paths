# Tokenized-stock collateral

Who can change the oracle price, wrapper exchange rate or multiplier used to value tokenized stock collateral? Which controls cap a change or delay it?

**Collateral value follows the stock feed, any separate token or wrapper conversion, and the lender’s debt quote, with different controls and delays at each step.**

The 2026-11-26 survey covers selected deployments on Ethereum, Base and Solana. Detailed price paths and controls cover the original 23-market inventory, including one pinned Morpho quote whose implementation remains unresolved. A supplemental eligibility replay raises the verified lower bound to 29 with one Morpho Blue market, three Midnight markets and two Kamino pools. See the [coverage limits](docs/RESULTS.md#discovery-bounds-and-remaining-leads) and [historical cases](docs/RESULTS.md#historical-reference-cases).

## Reproduce the inventory

From the repository root, use Python 3.10 or later.

```sh
python3 scripts/count_markets.py
python3 scripts/count_markets.py --inventory
python3 scripts/check_coverage.py
python3 -m unittest discover -s scripts -v
(cd evidence/2026-11-26 && sha256sum -c SHA256SUMS)
```

## Reproduce EVM pricing

Use Node.js 22 or later and npm. From the repository root, copy the reader to a task-specific disk directory for dependency installation. The replay and tests then run offline.

```sh
mkdir -p "$HOME/scratch/tokenized-collateral-paths"
evm_run=$(mktemp -d "$HOME/scratch/tokenized-collateral-paths/replay.XXXXXX")
cp scripts/evm/{package.json,package-lock.json,*.mjs} "$evm_run/"
npm ci --prefix "$evm_run" --ignore-scripts --no-audit --no-fund
node "$evm_run/read.mjs" --replay > "$evm_run/report.json"
node --test "$evm_run/pricing.test.mjs"
```

Optional live comparison against a keyless archive endpoint uses the same pinned block hashes. The Foundry spot check requires `cast` and `jq` on PATH and accepts any successful target/calldata entry from the snapshot.

```sh
node "$evm_run/read.mjs" --capture > "$evm_run/recapture.json"
cmp evidence/2026-11-26/evm-pricing-rpc.json "$evm_run/recapture.json"
scripts/evm/cast-check.sh regularSession 0x1e2b20b4703f97710c2600ea73179c6cd1e00b02 0xa035b1fe
```

## Reproduce Solana pricing

The Python 3.10+ reader replays the 11 Kamino routes and four Jupiter vaults with the standard library. The saved pricing account batch is slot 474,280,106. Inventory selection used slot 474,271,402, and the Jupiter API evidence has a separate timestamp.

```sh
python3 scripts/solana_pricing.py --replay
python3 -m unittest discover -s scripts -p 'test_solana_pricing.py' -v
(cd evidence/2026-11-26 && sha256sum -c SHA256SUMS)
```

An optional keyless recapture records a new finalized account batch and API observation. Keep the original pins for comparison. Solana’s public account endpoint serves current state, so use the saved evidence to replay the original slot.

```sh
mkdir -p "$HOME/scratch/tokenized-collateral-paths"
sol_run=$(mktemp -d "$HOME/scratch/tokenized-collateral-paths/solana-recapture.XXXXXX")
cp evidence/2026-11-26/{inventory.json,kamino-api.json,issuer-identities.json,solana-rpc.json.gz} "$sol_run/"
python3 scripts/solana_pricing.py --capture > "$sol_run/solana-pricing.json"
python3 scripts/solana_pricing.py --capture-api > "$sol_run/jupiter-pricing-api.json"
python3 scripts/solana_pricing.py --replay --evidence "$sol_run" > "$sol_run/report.json"
```

See the `inventory`, [results](docs/RESULTS.md), [method](docs/METHOD.md) and [source register](docs/SOURCES.md). The [Solana report](docs/SOLANA-PRICING.md) explains the route prices, governance evidence and open questions. The [EVM trust table](docs/EVM-TRUST.md) and [EVM patterns](docs/EVM-PATTERNS.md) include one Morpho NVDAc path with a pinned oracle quote and unresolved internals.
