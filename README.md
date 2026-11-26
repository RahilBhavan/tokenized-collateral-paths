# Tokenized-stock collateral

Who can change the oracle price, wrapper exchange rate or multiplier used to value tokenized stock collateral? Which controls cap a change or delay it?

The 2026-11-26 kill test verified **at least 23 independently configured markets**. In the 16-market EVM slice, the sourced stock feeds already include the issuer multiplier. Lending protocols differ in how they price the debt token, select or replace a source, and accept session-dependent prices.

## Reproduce the inventory

From the repository root, use Python 3.10 or later.

```sh
python3 scripts/count_markets.py
python3 scripts/count_markets.py --inventory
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

The `inventory` retains full market IDs. See the [results](docs/RESULTS.md), [method](docs/METHOD.md), [sources](docs/SOURCES.md), [trust table](docs/EVM-TRUST.md), and [pricing diagrams](docs/EVM-PATTERNS.md). The evidence measures deployed configuration and observed pricing at dated block pins. One Morpho NVDAc path has a pinned oracle quote and unresolved internals. Solana pricing and historical incidents are separate slices.
