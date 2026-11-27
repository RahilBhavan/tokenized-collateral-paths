# Quality review, round 1

- Rubric: v1
- Reviewer: claude-opus-5-5. The builder was GPT-6.2 Sol, so the reviewer is from a different model family.
- Reviewed HEAD: `b9f74ac8e85d1d60964c01d0d92d7aa8f5a554ed`, clean tree
- Reviewed at: 2026-11-27T03:35:04Z

This review covers the original private tree and its bundled inputs. The [publication audit](PUBLICATION.md#history-and-originals) maps that commit to its rewritten counterpart. The equivalent rewritten commit has a different tree. Scores and observations below remain historical.

The reviewer wrote only `QUALITY.json` and this file. No commit, push, transaction, outreach, paid key. No subagents.

## Scores

| Dimension | Score | Why |
| --- | ---: | --- |
| Answer | 6 | The question is clear. The one-line answer is two jargon-heavy sentences listing examples. It is not a synthesis a stranger gets in 10 seconds, and it does not count how many routes have a lending-layer bound on the stock quote. |
| Evidence | 8 | Every recomputed number matched. The five layers are kept apart and limits sit beside claims. The Edel case understates its primary source (no "manipulation", no "~78x"). The B20 immediate setter's "deprecated, emergency override only" qualifier is missing. The Ostium "primary" text comes from a third-party mirror. |
| Reproducibility | 9 | A clean `git archive` of HEAD reproduced everything byte-for-byte or to the documented values. Inputs are pinned with block hashes and checksums. Live spot checks matched. Minor issue: the Foundry check needs `cast`. |
| Usefulness | 6 | The cross-venue, pinned price-path and control tables are a real contribution. There is no named prior art and no statement of the delta. Size outside Morpho is not tabulated, so the count can mislead. |
| Completeness | 7 | All brief deliverables exist and the kill test passed honestly (23 ≥ 5, then 29). "Who" stops at role names, and "what timelock" is mostly open, although role holders and delays can be read with ordinary read-only calls. The project chose to defer this (DECISIONS #10); it was not blocked. |
| Documentation | 8 | All required documents are present, current and consistent with each other and the code (29 / 45 / 19 / 8 / 14 / 14,708.011870, 13 + 9 tests). HANDOFF does not record the disclosure-gate outcome. The prose is dense with qualifiers. |
| Post kit | 5 | Draft 1 crowds eight numbers into three claims, uses a mixed-unit sum that needs a footnote, and frames stock borrowing with Morpho dust only. Draft 2's 8-decimal pair hides a ~0.012% gap. Draft 5 has no takeaway. There are no cards, so the 20-word card rule is met trivially. All bodies are ≤ 280 weighted characters with one URL. |
| Code | 7 | The tests check observable values, and the EVM reader fails closed, with tests for the missing-response and changed-block-hash cases. The repair-round debt-size code that feeds the headline has no test. The Python decoders' rejection paths are untested. No dead or faked code was found in the read portions. |

**Overall = min = 5**, capped by the post kit.

## What I ran

Every command ran from a fresh export of the tracked files: `git archive b9f74ac | tar -x -C "$review_dir"`. The environment was Python 3.14.8, Node 24.22.0 and npm 11.20.0.

| Command | Result |
| --- | --- |
| `(cd evidence/2026-11-26 && sha256sum -c SHA256SUMS)` | 23/23 OK |
| `python3 scripts/count_markets.py` | lower bound 23. By venue: ETH Blue 4, Base Aave V4 1, Base Blue 11, Jupiter 4, Kamino 3. Decision `continue_broader_coverage` |
| `python3 scripts/count_markets.py --inventory` then `cmp` against `evidence/2026-11-26/inventory.json` | byte-identical |
| `python3 scripts/check_coverage.py` | 2,932 queried addresses, 54 indexed. Five additional (3 FLHYon, 1 USDY, 1 STRCon). Six supplemental keys verified |
| `python3 scripts/check_coverage.py --debt-size` | 19 keys, 8 below 1, 14 below 100, nominal 14708.011870. Group sums 97.155265 / 1.842244 / 14559.294979 / 49.719382, matching the RESULTS table |
| `python3 scripts/solana_pricing.py --replay`, `python3 scripts/solana_supplemental.py --replay` | exit 0 |
| `python3 -m unittest discover -s scripts -v` | 13 tests OK |
| `npm ci --prefix evm --ignore-scripts --no-audit --no-fund` (viem 2.58.7) | 13 packages |
| `node evm/read.mjs --replay`, `node evm/supplemental.mjs --replay` | exit 0 |
| `node --test evm/*.test.mjs` | 9 pass, 0 fail |
| `python3 scripts/check_pricing.py --evm-reader-dir evm` | `confirmed_market_count` 29, `priced_route_count` 45 |

### Independent arithmetic

I recomputed these with Python `Decimal` at 50 digits:

- **Aave cross quotes.** USD price ÷ 0.99987619 for all eight reserves matches the RESULTS column to 8 dp. RESULTS truncates; I round, so AMZNc, GOOGLc, TSLAc and SPCXc differ by 1e-8.
- **Unresolved NVDAc oracle.** `floor(1e34 × 15153047041 / 99987619)` = `1515492337206269508227813685612415673`. This is exact.
- **TSLAon selector deviation.** (382.115 − 381.825) / 382.115 = 0.0758933828821166%. This is exact.
- **Morpho raw-unit scaling.** The scale is `1e36 × 10^(loanDec − collDec)` with an 8-decimal feed: 8-decimal stock to 6-decimal USDC gives ×1e26, read back ÷1e34, and 18-decimal STRCon gives ×1e16, read back ÷1e24. This matches METHOD and RESULTS.
- **SNDK.** 613.403070 / 76.67538 = 8.0000004 shares per token.
- **Kamino stored cross quotes.** 3.385487328088 × 0.99985310 = 3.38499 and 21.048111967648 × 0.99985310 = 21.04502. Both are exact.
- **Kamino Scope cross quotes.** 3.415 / 0.99985008 and 12.05 / 0.99985008 match.
- **Debt counts.** Recounted per key from the replay output.

### Live read-only spot checks

These were keyless JSON-RPC calls with curl. Each one compared the block hash and the `eth_call` result against the snapshot at the saved pin:

- Base PublicNode, block 0x3b45570 (regular-session pin), Aftermarket `0x1e2b…0b02.price()`: hash and result match.
- Base PublicNode, block 62,656,321, unresolved NVDAc oracle `0xe0ae…69ea.price()`: hash and result match, and the value equals the floor expression above.
- Ethereum PublicNode, block 26,501,494, selector `0x4d2e…e6c8.price()`: hash and result match.

### Public-source spot checks

These were ordinary GETs:

- **Edel.** The X syndication record for status 2072154468058022033 is dated 2026-07-01T03:04:58Z. Edel attributed an approximately 78-fold collateral valuation to manipulation of the wrapped xStocks exchange rate. The repo's attribution of the wrapper layer is correct, but its wording is softer and leaves out the magnitude.
- **Galaxy Research (July 17).** Galaxy estimated the gross withdrawal at USD 23.75 million and attributed the incident to compromised signing credentials. This matches RESULTS.
- **Base B20 multipliers doc.** The documentation describes the deprecated immediate update as an emergency override that clears any pending update. The repo omits this qualifier.
- **Chainlink Ondo methodology.** At most 1% per 24-hour period for routine updates, a 24 h advance schedule, and a 30 min minimum before unpausing. This matches EVM-TRUST, which correctly separates the pinned STRCon 200 bps value from the docs' 1%.
- **CoinDesk.** HTTP 429. The CoinDesk attribution was not re-verified in this round.

## Challenges to the conclusions

1. **The count overstates usage unless size sits beside it.** 8 of 19 Morpho keys carry dust: 0.000993, 0.000992 and 0.010659 USDC, and several around 0.9, consistent with seed borrows. The disclosure is honest. But the README and Draft 1 talk about size only for Morpho. The large pools (Aave 8.27M USDC pooled, Opening Bell 3.52M outstanding, Jupiter vaults) never appear in a size table. A materiality-floor count, roughly 15 of 29 keys at ≥100 units if every non-Morpho key clears it, is the version a risk lead would quote. It needs computing, not estimating.
2. **"Who" means role names, not holders.** The trust tables are accurate about mechanisms. A risk lead's first question is "which address, and is it a Safe, a timelock or an EOA?", and that is answerable from public view functions at the existing pins. Deferring it (DECISIONS #10) leaves the brief's "who" and "what timelock" mostly open.
3. **The one-line answer should be a count, not a list.** The trust tables support a single structural statement: where bounds and delays sit (issuer multiplier, feed selection, debt quote) and where none sit at the lending layer. The README lists three examples instead.
4. **Incident framing.** The Edel case should use Edel's own characterization and its ~78x figure at the issuer-statement layer. It now reads as if no magnitude exists.
5. **The GLXY stored mark (21.05) is far from the current Scope product (12.05).** SOLANA-PRICING explains this adequately: the stored mark is 4,267,030 s (~49 days) old with the stale flag set. RESULTS line 172 states only "older timestamps". I am not asking for further investigation. I note only that RESULTS should carry the age or stale flag next to the number so it doesn't read as a mispricing.

I made no attempt to probe, simulate or enumerate exploitable behaviour. The private-disclosure gate in BRIEF.md is preserved as written: `data/` is empty, and nothing I read in the tracked files appears to warrant it. Only the builder can confirm the gate outcome, which should be written into HANDOFF.

## Residuals not counted against the project

- Posting, the choice of public evidence URL, making the repo public, and image design approval belong to Rahil.
- Offchain publisher internals (Chainlink and Pyth signer sets, the Ondo and Superstate rate methodologies) are not observable from public state. Leaving them open is correct.
- The unresolved Morpho NVDAc oracle (`0xe0ae…69ea`) has no verified source. Its exact-match observation is presented honestly as correspondence, not mechanism.
- Solana historical replay depends on saved finalized bytes, because the public RPC serves only current state. This is documented.

## Path to 9–10

The fixes are listed in the `QUALITY.json` gaps, all owned by an agent:

1. Rewrite the post kit around one claim each.
2. Add a cross-venue debt-size table and a materiality-floor count.
3. Add a prior-art section that states the delta.
4. Add a pinned EVM role-holder and delay table.
5. Write a count-based one-line answer.
6. Fix the Edel and B20 wording, and relabel the Ostium mirror.
7. Add debt-size and decoder-rejection tests.
8. Record the disclosure-gate outcome in HANDOFF.
