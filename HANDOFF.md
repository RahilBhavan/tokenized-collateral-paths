# Handoff · 2026-11-27 UTC

The five follow-up fixes passed verification for publication after the score-only review of `946be84`. The next independent review evaluates this revision. [Public repository](https://github.com/RahilBhavan/tokenized-collateral-paths)

The original series scored **5 → 7 → 9**, with the **9** on `f9d2641`. The subsequent independent score-only review of `946be84` gave it **9** overall and **10** each for evidence, reproducibility and completeness. [Original review record](docs/QUALITY.md) · [Review provenance](docs/DECISIONS.md#2026-11-27-utc--follow-up-on-the-score-only-review)

## Findings

- **25 of 45** routes accepted ordinary moves in the selected feed’s valid stock price without a verified lender-side jump cap. **15** had a lending-side stock-price rule, **four** bounded only the stock-to-debt ratio, and **one** was unresolved. No lending-layer waiting period for ordinary stock-price changes was verified. Stored feed selection and upstream changes have separate rules. [Route classes](docs/RESULTS.md#where-the-rules-apply)
- **15 of 29** market keys crossed the 100-unit floor in their measured loan asset. Six passed through the stock feed, five applied a stock-price rule and four bounded only the pair ratio. The table counts six pooled observations once each. [Debt cross-tab](docs/RESULTS.md#debt-by-loan-asset-and-stock-price-control)
- MAG7’s **8,272,284.261566 USDC** is pooled debt. At the pin, only stock reserves could contribute to collateral value. USDC was the sole non-stock reserve and had a **0 bps** factor under its only dynamic config key. Debt allocation by stock and borrower remains open. [MAG7 attribution](docs/RESULTS.md#why-mag7-collateral-attribution-is-stock-only)
- The Base DAO Level 1 payload queue was **24 h** at the pin. Institutional procedures and local rules establish specific steps. Effective delays for direct callers and unpublished approvals remain open. [Institutional authority](docs/EVM-TRUST.md#institutional-authority-and-effective-delays)
- Edel attributed the inflated valuation to manipulation of the wrapped xStocks exchange rate between wGOOGLx and GOOGLx. CoinDesk supplied the reference for the **~78×** comparison. The incident price series was outside the replay. [Historical references](docs/RESULTS.md#historical-reference-cases)

## Verification

- In a fixture-free export, run the [public README commands](README.md#run-it) and the default Node suite. Expect eight pinned calls with nine checked fields, **16 Python passes with 17 skips** and **five Node passes with five skips**. The strict suites exit nonzero with the missing-input diagnostic. [Dated checks](docs/PUBLICATION.md#follow-up-implementation-verification)
- From the authorized checkout root, run the [exact README replay](README.md#exact-historical-replay-with-authorized-local-inputs). Expect **23 matching input checksums**, byte-identical inventory, matching debt and route aggregates including the cross-tab, and **33 Python and 10 Node passes without skips**.

To test the pending working tree before commit, export tracked and nonignored files into a fresh scratch directory. Run these commands from the checkout root after the [README’s Node setup](README.md#exact-historical-replay-with-authorized-local-inputs) defines `evm_run`. After commit, `git archive HEAD | tar -x -C "$public_run"` can export the committed tree into a fresh directory instead.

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

All five draft evidence anchors resolve on public main. The linked Solana section explains why the reserve applies the mint multiplier once. Weighted lengths with URLs are **268, 263, 206, 245 and 252** in draft order. Run the link and length checks from the repository root.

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

Rahil approved public replay of authored-aggregate arithmetic and selected Base reads. Eight calls now cover nine fields, including MAG7 reserve count, reserve 7’s USDC address and latest key, and its key-0 factor. The full stock identity enumeration is documented separately. Exact market discovery and historical replay require authorized local inputs. Code is MIT licensed. The passive repair did not trigger the private-disclosure gate, which remains in force. [Public replay details](evidence/README.md) · [Publication and rights](docs/PUBLICATION.md)

The designated publication agent holds publication authority. Rahil decides which X drafts to post, if any, and handles posting. Any future card requires his design approval and may use at most 20 words.
