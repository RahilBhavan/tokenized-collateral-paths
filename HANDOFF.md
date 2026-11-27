# Handoff · 2026-11-27 UTC

**DONE for the round 1 implementation repair.** The working tree is based on `3e61630` and ready for Astra’s verification. **PARTLY DONE for exact public reproducibility.** The clean candidate reproduces headline analytical results and independently refetches five Base values. **NOT DONE for publication.** Final-tip validation and the decision on the narrower public replay scope remain pending. [Publication audit](docs/PUBLICATION.md)

## What was verified

- The initial kill test is still **23**. The expanded replay joins all **29 keys** to **45 routes**. **15 keys** reached 100 units of the measured debt asset. Six of those use pooled debt. Each market now has a labeled debt basis and an amount at its own pin or capture time. [Debt results](docs/RESULTS.md#debt-size-by-venue)
- **15 routes** had stock mark acceptance or anchoring rules, including nine Scope anchors. Four other routes had published absolute pair-ratio guards. Of the rest, 25 had neither class of stock-side control and one remains unresolved. Other tags distinguish stock multipliers, debt marks and switching feeds. The pinned Base DAO Level 1 queue delay was **24 h**. Other caller-specific or offchain delays remain open. [Route classes](docs/RESULTS.md#where-the-rules-apply) · [Institutional authority](docs/EVM-TRUST.md#institutional-authority-and-effective-delays)
- Same-block arithmetic puts the Aave-derived NVDAc/USDC quote **0.01876331 USDC per token** above the sampled direct Morpho quote. Edel attributed an approximately 78× wrapper valuation to exchange-rate manipulation. The amount is its reported figure. Ostium’s own channel corroborates the announcements surrounding its separate BTC/USD derivatives incident. [Prices](docs/RESULTS.md#evm-pricing-results-2026-11-26) · [Incidents](docs/RESULTS.md#historical-reference-cases)
- All **23 input checksums**, **23 Python tests**, **nine Node tests**, inventory byte comparison, both EVM and both Solana replays, private aggregate reconciliation, a live curl spot check, and relative links passed. The clean candidate passed all three fixture-free public tests and the five Base input hashes. A separate calculation checked the 29 raw debt amounts, threshold counts, Jupiter rounding, NVDAc cross-quote gap and GLXY age. [Exact replay commands](README.md#run-it) · [Extra spot check](evidence/README.md#exact-offline-replay-and-optional-recapture)
- The five X drafts weighed **216, 224, 255, 223 and 219** characters, including one prospective URL each. [Drafts](posts/DRAFTS.md)

## Draft length check

Run this from the repository root using `evm_run` as set up in the README.

```bash
npm install --prefix "$evm_run" twitter-text@3.1.0 --no-save --package-lock=false --ignore-scripts --no-audit --no-fund
NODE_PATH="$evm_run/node_modules" node - posts/DRAFTS.md <<'JS'
const { readFileSync } = require('node:fs')
const { parseTweet } = require('twitter-text')
const entries = readFileSync(process.argv[2], 'utf8').split(/^## /m).slice(1)
if (entries.length !== 5) process.exitCode = 1
for (const entry of entries) {
  const [heading, body] = entry.trim().split('\n\n')
  const result = parseTweet(body + ' https://example.com/tokenized-collateral-paths/results')
  console.log(result.weightedLength, result.valid, heading)
  if (!result.valid) process.exitCode = 1
}
JS
```

## Remaining gates and decisions

Private-disclosure gate did not trigger. The ignored `data/PRIVATE-DISCLOSURE.md` was not created. The historical review files remain unchanged.

Exact public replay still depends on unavailable historical Solana accounts and date-specific API inputs whose redistribution rights have not been established. The public aggregate replay cannot independently rediscover the inventory. The original capture files remain ignored. [Evidence scope](evidence/README.md)

Astra owns verification and is the only party with conditional GitHub publication authority. Before any publication, recheck the exact final main tip in a clean main-only clone, repeat the history and passive security/privacy scan, verify rights and source scope, and resolve or obtain acceptance of the exact-replay limit. Rahil retains the decisions on the X drafts, the public evidence URL and any posting. [Publication audit](docs/PUBLICATION.md)
