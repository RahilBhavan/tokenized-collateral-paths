# Handoff · 2026-11-28 UTC

Round five scored published `054b961` **9/10** ([review record](docs/QUALITY.md#round-5)). This revision repairs its agent-owned gaps: the AccessManager wording, the role 400 mapping in the public fetch, tests for the new fetch code, test counts, ROADMAP and Draft 4. The next step is the round-six independent review. Rahil decides whether to post any X draft. [Public repository](https://github.com/RahilBhavan/tokenized-collateral-paths)

The independent scores on record are **5 → 7 → 9** (the **9** on `f9d2641`), round four's **9** on `da759ee` and round five's **9** on `054b961` ([record](docs/QUALITY.md#round-5)). An earlier mention of a score-only review of `946be84` had no record and was removed. [Decision](docs/DECISIONS.md#2026-11-27-utc--follow-up-implementation-slice)

## Findings

- **25 of 45** routes take the feed’s stock price as published, with no verified lender-side jump cap. **15** had a lending-side stock-price rule, **four** bounded only the stock-to-debt ratio, and **one** was unresolved. No lending-layer waiting period for ordinary stock-price changes was verified. Stored feed selection and upstream changes have separate rules. [Route classes](docs/RESULTS.md#where-the-rules-apply)
- **15 of 29** market keys crossed the 100-unit floor in their measured loan asset. Six passed through the stock feed, five applied a stock-price rule and four bounded only the pair ratio. The table counts six pooled observations once each. [Debt cross-tab](docs/RESULTS.md#debt-by-loan-asset-and-stock-price-control)
- MAG7’s **8,272,284.261566 USDC** is pooled debt. At the pin, only stock reserves could contribute to collateral value. USDC was the sole non-stock reserve and had a **0 bps** factor under its only dynamic config key. Debt allocation by stock and borrower remains open. [MAG7 attribution](docs/RESULTS.md#why-mag7-collateral-attribution-is-stock-only)
- At Base block 62,656,321 the price-source selector maps to AccessManager role 400 (admin role 0). Aave’s AccessManager adds no target-admin or role-grant delay on that path: the configurator’s target-admin delay and role 400’s grant delay are both **0 s**, and the configurator is not closed. Any per-account execution delay for a role 400 holder is unread. [Reads](docs/RESULTS.md#accessmanager-delays-at-the-pin)
- The Base DAO Level 1 payload queue was **24 h** at the pin. Institutional procedures and local rules establish specific steps. Effective delays for direct callers and unpublished approvals remain open. [Institutional authority](docs/EVM-TRUST.md#institutional-authority-and-effective-delays)
- Edel attributed the inflated valuation to manipulation of the wrapped xStocks exchange rate between wGOOGLx and GOOGLx. CoinDesk supplied the reference for the **~78×** comparison. The incident price series was outside the replay. [Historical references](docs/RESULTS.md#historical-reference-cases)

## Verification

- In a fixture-free export, run the [public README commands](README.md#run-it) and the default Node suite. Expect fifteen pinned calls with sixteen checked fields, **24 Python passes with 17 skips** and **five Node passes with five skips**. The strict suites exit nonzero with the missing-input diagnostic. [Dated checks](docs/PUBLICATION.md#follow-up-implementation-verification)
- From the authorized checkout root, run the [exact README replay](README.md#exact-historical-replay-with-authorized-local-inputs). Expect **23 matching input checksums**, byte-identical inventory, matching debt and route aggregates including the cross-tab, and **41 Python and 10 Node passes without skips**.

To test a clean export, copy tracked and nonignored files into a fresh scratch directory. Run these commands from the checkout root after the [README’s Node setup](README.md#exact-historical-replay-with-authorized-local-inputs) defines `evm_run`. `git archive HEAD | tar -x -C "$public_run"` exports a committed tree the same way.

```bash
mkdir -p "$HOME/scratch/tokenized-collateral-paths"
public_run=$(mktemp -d "$HOME/scratch/tokenized-collateral-paths/public.XXXXXX")
(
  set -e -o pipefail
  git ls-files --cached --others --exclude-standard -z |
    tar --null -T - -cf - |
    tar -xf - -C "$public_run"
  cd "$public_run"
  test ! -e data/evidence/2026-11-26
  python3 scripts/rebuild_public.py --status
  python3 scripts/rebuild_public.py --fetch
  env -u REQUIRE_HISTORICAL_INPUTS python3 -m unittest discover -s scripts -v
  env -u REQUIRE_HISTORICAL_INPUTS node --test "$evm_run/"*.test.mjs
)
```

From the authorized checkout root, after the README’s Node setup, change to a wrong working directory. This command must fail with the missing historical inputs diagnostic even though the authorized checkout has its fixtures.

```bash
(cd scripts && REQUIRE_HISTORICAL_INPUTS=1 node --test "$evm_run/"*.test.mjs)
```

For the fixture-free export, run these two commands. Each should exit nonzero with the missing-input diagnostic. If the ignored fixture directory exists but files are missing, fixture tests fail in both modes.

```bash
(cd "$public_run" && REQUIRE_HISTORICAL_INPUTS=1 python3 -m unittest discover -s scripts -v)
(cd "$public_run" && REQUIRE_HISTORICAL_INPUTS=1 node --test "$evm_run/"*.test.mjs)
```

All five draft evidence anchors resolve on public main. The linked Solana section explains why the reserve applies the mint multiplier once. Weighted lengths with URLs are **268, 263, 206, 242 and 252** in draft order. Run the link and length checks from the repository root.

```bash
draft_run=$(mktemp -d "$HOME/scratch/tokenized-collateral-paths/drafts.XXXXXX")
npm install --prefix "$draft_run" twitter-text@3.1.0 --no-save --package-lock=false --ignore-scripts --no-audit --no-fund
curl -fsSL https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md > "$draft_run/results.html"
NODE_PATH="$draft_run/node_modules" node - posts/DRAFTS.md "$draft_run/results.html" <<'JS'
const { readFileSync } = require('node:fs');
const { parseTweet } = require('twitter-text');
const entries = readFileSync(process.argv[2], 'utf8').trim().split(/^## /m).slice(1);
const publishedResults = readFileSync(process.argv[3], 'utf8');
if (entries.length !== 5) process.exitCode = 1;
for (const entry of entries) {
  const [heading, body, evidence] = entry.trim().split('\n\n');
  const url = evidence.match(/^\[Public evidence\]\((https:\/\/github\.com\/[^)]+)\)$/)?.[1];
  if (!url) throw new Error(`Missing evidence URL for ${heading}`);
  const { hash } = new URL(url);
  if (!hash || !publishedResults.includes(`id="user-content-${hash.slice(1)}"`)) {
    throw new Error(`Missing public evidence anchor for ${heading}`);
  }
  const result = parseTweet(`${body} ${url}`);
  console.log(result.weightedLength, result.valid, heading);
  if (!result.valid) process.exitCode = 1;
}
JS
```

## Scope and decisions

Rahil approved public replay of authored-aggregate arithmetic and selected Base reads. Fifteen calls now cover sixteen fields, including MAG7 reserve count, reserve 7’s USDC address and latest key, its key-0 factor and seven AccessManager reads (authority, target-admin delay, closed flag, role 400 grant delay, the price-source selector's role and role 400's admin role). The full stock identity enumeration is documented separately. Exact market discovery and historical replay require authorized local inputs. Code is MIT licensed. The AccessManager reads are configuration values with no exploit path, so the private-disclosure gate was not triggered. It remains in force. [Public replay details](evidence/README.md) · [Publication and rights](docs/PUBLICATION.md)

The designated publication agent holds publication authority. Rahil decides which X drafts to post, if any, and handles posting. Any future card requires his design approval and may use at most 20 words.
