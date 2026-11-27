# Handoff · 2026-11-27 UTC

**DONE**. The final implementation repair passed local verification. The three-review cap is reached. The scores were **5 → 7 → 9**, with the independent **9** on published Round 2 repair `f9d2641`. The final repair is published on main without a fourth score. [Review history](docs/QUALITY.md) · [Public repository](https://github.com/RahilBhavan/tokenized-collateral-paths)

## Findings

- **25 of 45** routes passed through valid stock-feed prices on ordinary updates. **15** had a lending-side stock-price rule, **four** bounded only the stock-to-debt ratio, and **one** was unresolved. No lending-layer waiting period for ordinary stock-price changes was verified. The rule types include moving anchors, deviation checks and absolute price bands. [Route classes](docs/RESULTS.md#where-the-rules-apply)
- MAG7’s **8,272,284.261566 USDC** is pooled debt. At the pin, only stock reserves could contribute to collateral value. USDC was the sole non-stock reserve and had a **0 bps** factor under its only dynamic config key. Debt allocation by stock and borrower remains open. [MAG7 attribution](docs/RESULTS.md#why-mag7-collateral-attribution-is-stock-only)
- The Base DAO Level 1 payload queue was **24 h** at the pin. Institutional procedures and local rules establish specific steps. Effective delays for direct callers and unpublished approvals remain open. [Institutional authority](docs/EVM-TRUST.md#institutional-authority-and-effective-delays)
- Edel attributed the inflated valuation to manipulation of the wrapped xStocks exchange rate between wGOOGLx and GOOGLx. CoinDesk supplied the reference for the **~78×** comparison. The incident price series was outside the replay. [Historical references](docs/RESULTS.md#historical-reference-cases)

## Verification

- In a fixture-free export, run the [public README commands](README.md#run-it) and the default Node suite. Expect eight pinned calls with nine checked fields, **10 Python passes with 17 skips** and **five Node passes with five skips**. The strict suites must fail in the fixture-free export. [Dated checks](docs/PUBLICATION.md#round-3-final-repair-verification)
- From the authorized checkout root, run the [exact README replay](README.md#exact-historical-replay-with-authorized-local-inputs). Expect **23 matching input checksums**, byte-identical inventory, matching debt and route aggregates, and **27 Python and 10 Node passes without skips**.

For a fixture-free export of the published tree, run `git archive HEAD | tar -x -C "$public_run"` with an empty task directory as `public_run`.

From the authorized checkout root, after the README’s Node setup, change to a wrong working directory. This command must fail with the missing historical inputs diagnostic even though the authorized checkout has its fixtures.

```bash
(cd scripts && REQUIRE_HISTORICAL_INPUTS=1 node --test "$evm_run/"*.test.mjs)
```

For the fixture-free export, use the README’s Node setup and run these two commands from its root. Each should exit nonzero. With the default mode, they instead pass with explicit skips. If the ignored fixture directory exists but files are missing, fixture tests fail in both modes.

```bash
REQUIRE_HISTORICAL_INPUTS=1 python3 -m unittest discover -s scripts -v
REQUIRE_HISTORICAL_INPUTS=1 node --test "$evm_run/"*.test.mjs
```

All five draft evidence anchors resolve on public main. Run the weighted length check from the repository root after the Node setup in the [README](README.md#run-it).

```bash
npm install --prefix "$evm_run" twitter-text@3.1.0 --no-save --package-lock=false --ignore-scripts --no-audit --no-fund
NODE_PATH="$evm_run/node_modules" node - posts/DRAFTS.md <<'JS'
const { readFileSync } = require('node:fs');
const { parseTweet } = require('twitter-text');
const entries = readFileSync(process.argv[2], 'utf8').trim().split(/^## /m).slice(1);
if (entries.length !== 5) process.exitCode = 1;
for (const entry of entries) {
  const [heading, body, evidence] = entry.trim().split('\n\n');
  const url = evidence.match(/^\[Public evidence\]\((https:\/\/github\.com\/[^)]+)\)$/)?.[1];
  if (!url) throw new Error(`Missing evidence URL for ${heading}`);
  const result = parseTweet(`${body} ${url}`);
  console.log(result.weightedLength, result.valid, heading);
  if (!result.valid) process.exitCode = 1;
}
JS
```

## Scope and decisions

Rahil approved public replay of authored-aggregate arithmetic and selected Base reads. Eight calls now cover nine fields, including MAG7 reserve count, reserve 7’s USDC address and latest key, and its key-0 factor. The full stock identity enumeration is documented separately. Exact market discovery and historical replay require authorized local inputs. Code is MIT licensed. The passive repair did not trigger the private-disclosure gate, which remains in force. [Public replay details](evidence/README.md) · [Publication and rights](docs/PUBLICATION.md)

Astra verified the final repair against the clean public export and the authorized historical inputs. The project loop is complete. Rahil decides which X drafts to post, if any, and handles posting. Any future card requires his design approval and may use at most 20 words.
