# Tokenized-stock collateral

Who can change the oracle price, wrapper exchange rate or multiplier used to value tokenized stock collateral? Which controls cap a change or delay it?

**Collateral value follows the stock feed, any separate token or wrapper conversion, and the lender’s debt quote, with different controls and delays at each step.**

The 2026-11-26 survey confirms **29 market keys and 45 stock-collateral routes** on Ethereum, Base and Solana, each with a replayable price observation. One Morpho oracle has a pinned quote with an unresolved implementation. Another has a typed holiday error and a numeric regular-session quote. Stored Solana marks and cached Scope inputs are dated separately. See the [coverage limits](docs/RESULTS.md#discovery-bounds-and-remaining-leads) and [historical cases](docs/RESULTS.md#historical-reference-cases).

## Reproduce the inventory

From the repository root, use Python 3.10 or later.

```sh
python3 scripts/count_markets.py
python3 scripts/count_markets.py --inventory
python3 scripts/check_coverage.py
(cd evidence/2026-11-26 && sha256sum -c SHA256SUMS)
```

## Reproduce EVM pricing

Use Node.js 22 or later and npm. From the repository root, copy the reader to a task-specific disk directory for dependency installation. The replay and tests then run offline.

```sh
mkdir -p "$HOME/scratch/tokenized-collateral-paths"
evm_run=$(mktemp -d "$HOME/scratch/tokenized-collateral-paths/replay.XXXXXX")
cp scripts/evm/{package.json,package-lock.json,*.mjs} "$evm_run/"
npm ci --prefix "$evm_run" --ignore-scripts --no-audit --no-fund
node "$evm_run/read.mjs" --replay > "$evm_run/baseline.json"
node "$evm_run/supplemental.mjs" --replay > "$evm_run/supplemental.json"
node --test "$evm_run/"*.test.mjs
```

Optional live comparison against a keyless archive endpoint uses the same pinned block hashes. The Foundry spot check requires `cast` and `jq` on PATH and accepts any successful target/calldata entry from the snapshot.

```sh
node "$evm_run/read.mjs" --capture > "$evm_run/recapture.json"
cmp evidence/2026-11-26/evm-pricing-rpc.json "$evm_run/recapture.json"
node "$evm_run/supplemental.mjs" --capture > "$evm_run/supplemental-recapture.json"
cmp evidence/2026-11-26/supplemental-evm-rpc.json "$evm_run/supplemental-recapture.json"
scripts/evm/cast-check.sh regularSession 0x1e2b20b4703f97710c2600ea73179c6cd1e00b02 0xa035b1fe
```

## Reproduce Solana pricing

The Python 3.10+ readers replay 14 stock routes across five Kamino pools and four Jupiter vaults with the standard library. The original pricing batch is slot 474,280,106. Opening Bell and STRCx share a separate pricing batch at slot 474,287,774. The Jupiter API evidence has its own timestamp.

```sh
python3 scripts/solana_pricing.py --replay
python3 scripts/solana_supplemental.py --replay
```

An optional keyless recapture records a new finalized account batch and API observation. Keep the original pins for comparison. Solana’s public account endpoint serves current state, so use the saved evidence to replay the original slot.

```sh
mkdir -p "$HOME/scratch/tokenized-collateral-paths"
sol_run=$(mktemp -d "$HOME/scratch/tokenized-collateral-paths/solana-recapture.XXXXXX")
cp evidence/2026-11-26/{inventory.json,kamino-api.json,issuer-identities.json,solana-rpc.json.gz} "$sol_run/"
python3 scripts/solana_pricing.py --capture > "$sol_run/solana-pricing.json"
python3 scripts/solana_pricing.py --capture-api > "$sol_run/jupiter-pricing-api.json"
python3 scripts/solana_pricing.py --replay --evidence "$sol_run" > "$sol_run/report.json"
cp evidence/2026-11-26/{superstate-coverage.json,strcx-coverage.json,supplemental-pyth-symbols.json} "$sol_run/"
python3 scripts/solana_supplemental.py --capture > "$sol_run/supplemental-solana-rpc.json"
python3 scripts/solana_supplemental.py --replay --evidence "$sol_run" > "$sol_run/supplemental-report.json"
```

## Verify complete pricing coverage

After installing the EVM reader dependency above, run the following from the repository root. The coverage report joins the four offline replays to the confirmed inventory by full market and route keys. It prints **29** for `confirmed_market_count` and **45** for `priced_route_count`.

```sh
python3 scripts/check_pricing.py --evm-reader-dir "$evm_run" > "$evm_run/coverage.json"
python3 -m unittest discover -s scripts -v
(cd evidence/2026-11-26 && sha256sum -c SHA256SUMS)
git diff --check
```

See the `inventory`, [results](docs/RESULTS.md), [method](docs/METHOD.md) and [source register](docs/SOURCES.md). The [Solana report](docs/SOLANA-PRICING.md) explains the route prices, governance evidence and open questions. The [EVM trust table](docs/EVM-TRUST.md) and [EVM patterns](docs/EVM-PATTERNS.md) include one Morpho NVDAc path with a pinned oracle quote and unresolved internals.

The [draft posts](posts/DRAFTS.md) link back to the corresponding results.
