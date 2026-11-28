# Quality reviews

The current round comes first. Earlier rounds are kept unchanged below as history.

# Round 6

- Rubric version 1. Reviewer: claude-opus-5-5 (builder: a different model family). Reviewed head `a70d9cb85422be918a7de7fb59bf993f1807d24f` (clean, equal to origin/main). Reviewed at 2026-11-28T21:21:43Z.
- Scope: wrote only `QUALITY.json` and this file. Heavy runs went through the workload gate. The authorized inputs were copied into a scratch clone for the strict mutant runs and deleted afterwards.

**Overall 9/10 (rounds 5, 7, 9, 9, 9, 9).** Every round-five gap is closed, and the role 400 mapping now replays from a clean clone. Seven of eight dimensions are at 10. Code stays at 9 because two input guards still have no test, and one ROADMAP line omits two venues.

## Scores

| Dimension | R5 | R6 | One-line reason |
| --- | ---: | ---: | --- |
| Answer | 10 | 10 | Headline count and one-line answer unchanged and accurate. |
| Evidence | 9 | 10 | AccessManager wording now bounds only what was read. |
| Reproducibility | 9 | 10 | Public fetch reads the selector's role (400) and its admin role (0) live; strict replay byte-identical. |
| Usefulness | 10 | 10 | Unchanged. |
| Completeness | 10 | 10 | Brief delivered; role-holder mapping is a brief exclusion, documented. |
| Documentation | 9 | 9 | Counts current; ROADMAP current state omits Jupiter Lend and Aftermarket (cosmetic). |
| Post kit | 9 | 10 | Draft 4 is unambiguous; all five drafts are one claim with an evidence link. |
| Code | 9 | 9 | 9/13 fresh mutants killed; two real guard survivors (date check, duplicate loan asset). |

## What I ran

| Check | Result |
| --- | --- |
| Fresh clone: `rebuild_public.py --status`, `--fetch` | exit 0; live Base read matched 16 fields including role 400, admin role 0, delays 0 s, not closed |
| Fresh clone: `python3 -m unittest discover -s scripts` | 41 tests, 17 skipped, OK |
| Authorized checkout: README exact replay (checksums, inventory, debt, EVM, Solana, pricing, compare-private) | 23 checksums OK, inventory byte-identical, `private_debt_and_route_aggregates_match: true` |
| Strict suites | 41 Python OK, 10 Node pass |
| Spot checks | NVDAc/USD 151.53047041 and MAG7 debt 8,272,284.261566 USDC read live; Aave minus Blue 0.01876331 USDC = 1.238 bps, matching 'about 2 cents' and '1.24 bps' |

## Fresh mutants (13, rebuild_public.py, strict suite, each reverted; trees clean)

9 killed. Survivors: date check (real), duplicate-loan-asset guard (real), 'Morpho ' prefix (equivalent: Midnight has 0 keys under one unit), rpc error clause (near-equivalent).

## Round-5 gaps

| Gap | Status |
| --- | --- |
| Evidence: AccessManager wording | Closed |
| Reproducibility: role 400 mapping in public fetch | Closed (read live) |
| Documentation: README and ROADMAP counts | Closed |
| Code: authority check, analysis comparison, zero-count cell | Closed |
| Post kit: Draft 4 | Closed |

## Remaining agent fixes

1. Code: tests for the pinned-date check and a duplicate loan asset in the cross-tab.
2. Documentation: name all five venues in ROADMAP's current state.

Rahil: which drafts to post; any future card's design; scheduled watcher or registry site.

# Round 5

- Rubric: v1
- Reviewer: claude-opus-5-5. The builder was GPT-6.2 Sol, so the reviewer comes from a different model family. Fresh pass; every check was rerun.
- Reviewed HEAD: `054b961abf42630ef87b9d1e5b40f235d01f8be9`, clean tree, equal to public `origin/main`. The ROADMAP commit after repair `36b26c0` was read for coherence only.
- Reviewed at: 2026-11-28T20:05:32Z
- Scope: wrote only `QUALITY.json` and this file. Network reads were the documented keyless Base archive calls, a few extra AccessManager views at the same pin (below), the public GitHub RESULTS page and the npm registry (`viem@2.58.7`, `twitter-text@3.1.0`). Heavy runs went through the workload gate. No rate limit was hit.

**Overall 9/10 (rounds: 5, 7, 9, 9, 9).** All four round-four gaps are closed, and the new AccessManager reads verify live. The cap comes from small items introduced by the repair: an "adds no wait" overclaim in RESULTS and HANDOFF, the role-400 mapping that gives the new reads their meaning is not in the public fetch, stale test counts in the README and ROADMAP, untested new fetch code, and a wording nit in Draft 4.

## Scores

| Dimension | R4 | R5 | One-line reason |
| --- | ---: | ---: | --- |
| Answer | 9 | 10 | The bold lead is now plain: 25 of 45 routes take the feed's stock price as published, with no lender-side jump cap found. Who sets the price follows in one sentence. |
| Evidence | 10 | 9 | Every number I checked matched. RESULTS ("The AccessManager adds none of its own on this path") and HANDOFF ("adds no wait on the price-source selector") overclaim: the unread per-account execution delay is itself an AccessManager wait. The README's "no target or role-grant delay" is the accurate wording. |
| Reproducibility | 10 | 9 | Everything documented reproduces (below). The three new delays can be re-read publicly, but the selector-to-role-400 mapping that ties them to the price source cannot. It is only in the private snapshot. |
| Usefulness | 9 | 10 | The account-independent bound is now read and published: target-admin delay 0 s, configurator open, role 400 grant delay 0 s, plus the 24 h DAO queue. Per-account delays need the holder mapping the brief excludes. That is the most useful version answerable today. |
| Completeness | 10 | 10 | Brief delivered against the revised scope. |
| Documentation | 9 | 9 | The provenance gap is closed. New staleness: README says 16 pass / 17 skip and 33 Python tests (actual 17 / 17 and 34; HANDOFF and PUBLICATION are right). ROADMAP's current state still lists the round-four gaps as open. |
| Post kit | 9 | 9 | Draft 4 is now one claim (228 weighted, anchor resolves). "So Kamino adds none" and "from Kamino's own price chain" are still vague for a stranger. |
| Code | 10 | 9 | The new fetch test checks call data, values and changed-value rejection. However, the new authority-consistency branch is never reached by a test, and two mutants in it survive. The new analysis.json comparisons in `main()` are untested. |
| **Overall (lowest)** | **9** | **9** | |

## What I ran

| Check | Result |
| --- | --- |
| `git archive HEAD` into scratch; `rebuild_public.py --status`, `--fetch` | Exit 0. 29 markets, 45 routes, 15 keys ≥100; NVDAc cross 151.54923372, +0.01876331 USDC, 1.238253 bps. Live fetch from PublicNode at block 0x3bc0f41 (hash `0x5003…3b5c` matches): all fourteen fields matched, including both `authority()` words = `0x4010c946…1cc6`, admin delay 0, closed 0, grant delay 0. |
| Public `unittest`, then strict | 34 run, 17 skipped, OK; strict exits with 7 errors (missing-input diagnostic). README says 16 pass / 33 tests (stale). |
| README exact replay from the authorized checkout (Node 24.22, `npm ci`) | 23/23 checksums OK, inventory `cmp` identical, `private_debt_and_route_aggregates_match: true`, strict Python 34/34, strict Node 10/10. |
| Independent AccessManager reads (viem 2.58.7, own script, same block) | Selectors computed: `0x4c1da1e2`, `0xa166aa89`, `0x12be8727`, `0xbf7e214f`, matching SOURCES. Spoke and configurator `authority()` = `0x4010…1cc6`; `getTargetAdminDelay` 0; `isTargetClosed` false; `getRoleGrantDelay(400)` 0. Extra: `getTargetFunctionRole(configurator, 0x7f1e3675)` = **400** (`updateReservePriceSource(address,uint256,address)` from the pinned SpokeConfigurator source), confirming the role claim; `getRoleAdmin(400)` = 0 (ADMIN_ROLE). |
| Spot checks | 151.53047041 / 0.99987619 = 151.549233721; 0.01876331 / 151.53047041 × 10⁴ = 1.2383 bps (README "about 1.24 bps"); MAG7 debt raw 8,272,284,261,566 matches the live read. |
| Draft check (HANDOFF script, twitter-text 3.1.0, live public RESULTS page) | 268 / 263 / 206 / 228 / 252, all valid; all five anchors resolve; the new `accessmanager-delays-at-the-pin` anchor is live. |

## Mutation probe (13 single-line mutants, strict suites, each reverted)

Killed (8): authority equality inverted, pinned checksum mismatch accepted, block-date check inverted, pair-ratio class inverted, bps scale 10,000→1,000, Aave given a stock control, V2 price +1 (Node), 100-unit floor `>=`→`>`.
Survived (5): the authority/manager consistency `raise` replaced by `pass`; grant-delay selector dropped from the manager set (both in new code, redundant with the checksum pins and never reached by a test); `main()` no longer comparing `access_manager_configurator_target_closed` to analysis.json; `or count == 0` removed from the cross-tab cell check; Kamino active-debt shift `>> 60`→`>> 59` in `count_markets.py` (equivalent on the data: inventory still byte-identical, only used as a >0 / below-limit predicate).
Tree clean afterwards (`git status` empty).

## Round-4 gaps

| Gap | Status |
| --- | --- |
| Documentation: unrecorded score-only review; pre-commit wording | Closed |
| Answer: hard-to-parse lead | Closed |
| Usefulness: account-independent AccessManager bound | Closed (verified live; wording and role-mapping residue are new gaps) |
| Post kit: Draft 4 jargon | Closed (wording nit remains) |

## Remaining gaps

Agent: (1) replace "adds no wait / adds none" in RESULTS and HANDOFF with the README's target-admin/role-grant wording; (2) add `getTargetFunctionRole(configurator, 0x7f1e3675)` = 400 to the public fetch, SOURCES and a test; (3) fix the README's 16/33 test counts and ROADMAP's current state; (4) test or remove the fetch consistency block, and test `main()`'s new comparisons and the zero-count cell; (5) tighten Draft 4's "adds none" sentence. Rahil: posting, any future card, and any scheduled watcher or site from ROADMAP. Details in `QUALITY.json`.

# Round 4

- Rubric: v1
- Reviewer: claude-opus-5-5. The builder was GPT-6.2 Sol, so the reviewer comes from a different model family. Fresh pass; every check was rerun.
- Reviewed HEAD: `da759eeb800e3e5dae1f3f351f1ab0f66b90d93e`, clean tree, equal to public `origin/main`
- Reviewed at: 2026-11-28T19:05:55Z
- Scope: wrote only `QUALITY.json` and this file. Network reads were the documented keyless Base archive calls in `rebuild_public.py --fetch` and the npm registry for the pinned EVM dependencies. Heavy runs went through the workload gate.

**Overall 9/10 (rounds: 5, 7, 9, 9).** All round-three fixes landed and verify. The MAG7 stock-only claim is now inside the scripted fetch, strict mode makes missing inputs fail, and the drafts are fixed. The cap comes from documentation (an unrecorded "score-only review" is cited as a score), a hard-to-parse lead sentence, the optional AccessManager bound and one jargon-heavy draft.

## Scores

| Dimension | R3 | R4 | One-line reason |
| --- | ---: | ---: | --- |
| Answer | 9 | 9 | Who sets the price is now named. The bold lead sentence ("accepted ordinary moves in the selected feed's valid stock price without a verified lender-side jump cap") is still hard to parse. |
| Evidence | 9 | 10 | Stale dynamic-key sentence fixed; every number I checked matched a live pinned read or the replay. |
| Reproducibility | 10 | 10 | Public export: `--status` and `--fetch` pass (nine fields match the pinned block hash), 16 pass / 17 skip, strict mode fails as documented. Authorized replay: 23/23 checksums, byte-identical inventory, aggregates and cross-tab match, 33/33 Python and 10/10 Node in strict mode. |
| Usefulness | 9 | 9 | The debt-by-control cross-tab adds a decision-relevant view. The account-independent AccessManager delays are still unread. |
| Completeness | 10 | 10 | Brief delivered against the revised scope. |
| Documentation | 9 | 9 | STATE, HANDOFF and DECISIONS cite a "score-only review of 946be84" with scores but no reviewer, time or record; HANDOFF still says "pending working tree before commit". |
| Post kit | 9 | 9 | Drafts 3 and 5 fixed. Draft 4 has no number and needs domain knowledge to see the point. |
| Code | 9 | 10 | Strict mode works in both runtimes (I confirmed the wrong-directory Node run fails). 12 of my 13 mutants were killed; the survivor is equivalent on the data. |
| **Overall (lowest)** | **9** | **9** | |

## What I ran

| Check | Result |
| --- | --- |
| `git archive HEAD` into scratch; `rebuild_public.py --status`, `--fetch` | Exit 0. 29 markets, 45 routes, 15 keys ≥100; NVDAc cross 151.54923372, +0.01876331 USDC, 1.238253 bps. Live fetch from PublicNode at block 0x3bc0f41 (hash matches): NVDAc 15153047041, USDC 99987619, debt 8,272,284.261566, delay 86,400, reserve count 9, reserve 7 key 0, factor 0. |
| Public `unittest`, then strict | 33 run, 17 skipped, OK; strict exits with 7 errors (missing-input diagnostic) |
| README exact replay from the authorized checkout (Node 24.22, `npm ci`) | 23 checksums OK, `cmp` inventory identical, `private_debt_and_route_aggregates_match: true`, strict Python 33/33, strict Node 10/10. From `scripts/`, strict Node fails as documented. |
| Spot checks | 151.53047041 / 0.99987619 = 151.549233721 (README cross quote); 0.01876331 / 151.53047041 × 10⁴ = 1.2383 bps; MAG7 debt raw 8,272,284,261,566 matches the live read; debt bins sum to 29 and the ≥100 column to 15. |

## Mutation probe (13 single-line mutants, strict suite)

Killed (12): unresolved class dropped, pair-ratio reclassified, 100-unit floor `>=`→`>`, Kamino pooled basis dropped, cross quote multiplied, bps over cross, Midnight given a stock control, Aave given a stock control, Ethereum direct given an anchor, cross-tab reconciliation disabled, pinned checksum disabled, Kamino Backpack anchored.
Survived (1): `morpho_keys_below_one_loan_unit` counting all venues; equivalent because non-Morpho venues have no keys below one unit.

## Round-3 gaps

| Gap | Status |
| --- | --- |
| Post kit: Draft 5 quote | Closed |
| Post kit: Draft 3 lead | Closed |
| Answer: who sets the price | Closed |
| Evidence: stale dynamic-key sentence; METHOD wording | Closed |
| Reproducibility: MAG7 eligibility outside the fetch | Closed |
| Code: cwd-relative Node skips | Closed |
| Documentation: e128b5a staleness | Closed (new provenance gap) |
| Usefulness: AccessManager bound | Partly (explanatory sentence only) |

## Remaining gaps

Agent: (1) record or remove the unrecorded score-only review, and update STATE/HANDOFF for round four; (2) plainer lead sentence; (3) optional AccessManager reads at the existing pin; (4) rewrite Draft 4 as a plain claim. Rahil: posting and any future card. Details in `QUALITY.json`.

# Round 3 (final)

- Rubric: v1
- Reviewer: claude-opus-5-5. The builder was GPT-6.2 Sol, so the reviewer is from a different model family. This was an independent pass. It reran every check rather than relying on the round 2 conclusions.
- Reviewed HEAD: `f9d26411231e41bb9540b07ee0258d424440c12a`, clean tree, equal to public `origin/main`
- Reviewed at: 2026-11-27T04:52:35Z

The reviewer wrote only `QUALITY.json` and this file. No commit, push, post, outreach, transaction, key, paid API, timer, Tenderly or subagent. The network reads were the documented keyless Base archive calls, nine extra MAG7 Spoke view calls at the existing pin, the pinned Aave V4 Spoke source from GitHub, the public Edel syndication record, the public GitHub page for the draft anchors, and the npm registry for `twitter-text@3.1.0`. There was no probing, operator or signer mapping, simulation or attack reproduction.

## Scores

| Dimension | Score | Why |
| --- | ---: | --- |
| Answer | 9 | The title and bold lead now give the plain split: 25 of 45 routes pass the feed's stock price through, 15 add a lending-side stock rule, 4 bound only the stock/debt ratio, 1 is unresolved, and no lending-layer wait was verified. The 2–5% and USD 10–30 widths sit next to it. Residual: the question asks "who", and the lead never names who sets the price. "Moving feed as the stock-price anchor" is still jargon. |
| Evidence | 9 | Every number I recomputed matched a replay output, a pinned read or a primary source. The new MAG7 attribution holds against both state and source (below). Layers are kept apart. Residuals: RESULTS keeps a stale hedge ("a position may carry an earlier dynamic key") that the pinned state now rules out. Draft 5 credits Edel with "its actual value", which the available primary record does not show. |
| Reproducibility | 9 | Clean public export: `--status`, `--fetch` (five pinned values, block hash `0x5003…3b5c`) and both suites pass, with explicit skips. Clean export plus authorized inputs: 23/23 checksums, byte-identical inventory, all four replays, private reconciliation, 26 Python and 9 Node tests, and `debt.json` and `coverage.json` byte-identical to the earlier verification run. Residual: the stock-only MAG7 claim used in Draft 2 depends on manual Foundry calls and is not covered by the scripted fetch or a test. |
| Usefulness | 9 | Prior art is named with a delta. The cross-venue route-class, debt-size and control tables are something a risk team would cite. The MAG7 8.27M USDC is now shown to be borrowed in a pool where only stock reserves count as collateral, the strongest size figure available without borrower-level mapping. Residual: effective delays for the upstream immediate-effect setters are still mostly unverified. The revised brief excludes per-account mapping. An optional account-independent bound is listed. |
| Completeness | 10 | Against the brief at this head, every deliverable is present: valuation paths across Morpho (Base and Ethereum), Kamino, Aave, Jupiter and the Aftermarket; wrapper, multiplier and debt-quote layers; institutions, roles, bounds and verified delays; both incidents; read-only viem and Python checks; trust tables; 12 pattern diagrams; a dated inventory with pins; five drafts; and this review. Nothing is half-built. The unresolved oracle is reported as unresolved. |
| Documentation | 9 | README, METHOD, RESULTS, SOURCES, DECISIONS, PUBLICATION and evidence/README agree with the code and with each other on 23 / 29 / 45 / 25 / 15 / 4 / 1 / 22 / 15 / 8, on 8,272,284.261566 USDC and 86,400 s, and on the 9 + 17 skipped / 26 and 4 + 5 skipped / 9 test counts. Residual: HANDOFF, STATE and PUBLICATION still describe the repair as local work based on `e128b5a` awaiting review. It is published as `f9d2641`. |
| Post kit | 9 | Five text-only drafts, one point each, each linked to a GitHub anchor that resolves (checked on the public page). Weighted lengths with the real URLs are 268 / 263 / 224 / 255 / 241, all valid and matching PUBLICATION. With no cards, the 20-word card rule holds. Draft 1 now carries the headline. Draft 2's stock-only claim is true at the pin. Residuals: Draft 5's "its actual value" attribution, and Draft 3 buries its point behind an opening fragment. |
| Code | 9 | `route_controls.classify` has direct tests for every pattern, both Kamino branches, both v2 chains and unknown-pattern rejection, plus a fixture-backed cohort assertion. Input-dependent tests skip cleanly when the directory is absent and fail closed when it is present but broken. No dead or faked code was found. Residual: the Node fixture tests use a path relative to the working directory, so running them from outside the repository root skips all five while the inputs exist and still reports green. |

**Overall = min = 9.** Only small wording, currency and coverage items remain. Every one has an owner and a fix in `QUALITY.json`.

## What I ran

I made two clean `git archive f9d2641` exports in my own scratch directory outside the repository. One had no inputs. The other had a copy of the authorized original inputs in the ignored `data/evidence/2026-11-26/`. For Node I linked an existing install whose `package-lock.json` is byte-identical to the tracked one, without modifying it. The environment was Python 3.14.8 and Node 24.22.0. The authorized replay ran under the shared workload gate.

### Public tree, no original inputs

| Command | Result |
| --- | --- |
| `python3 scripts/rebuild_public.py --status` | exit 0. 23 initial / 29 markets, 45 routes. Stock-side 15, ratio-only 4, none 25, unknown 1. Debt-quote bounds 22. 15 keys ≥100 units, 8 Morpho keys <1. NVDAc delta 0.01876331 USDC (1.238253 bps). MAG7 debt 8,272,284.261566 USDC, Level 1 delay 86,400 s |
| `python3 scripts/rebuild_public.py --fetch` | exit 0. Base block 62,656,321, hash `0x500379a7…203b5c`, timestamp 2026-11-26T19:33:59Z. All five values match the manifest and analysis.json |
| `python3 -m unittest discover -s scripts -v` | 26 run, 9 pass, 17 skipped with a message naming the missing directory |
| `node --test <run>/*.test.mjs` | 9 tests, 4 pass, 5 skipped, 0 fail |
| `cast-check.sh regularSession 0x1e2b…0b02 0xa035b1fe` (curl path) | exit 0. The result decodes to 143.58419809 USDC per NVDAc, the RESULTS regular-session quote |

### Clean export with authorized original inputs (README "Exact historical replay")

| Command | Result |
| --- | --- |
| `sha256sum -c ../../../evidence/2026-11-26/SHA256SUMS` | 23/23 OK, 0 failures |
| `count_markets.py`, then `--inventory` and `cmp` | lower bound 23, decision `continue_broader_coverage`. Inventory byte-identical |
| `check_coverage.py`, `check_coverage.py --debt-size` | exit 0 |
| `read.mjs --replay`, `supplemental.mjs --replay`, `solana_pricing.py --replay`, `solana_supplemental.py --replay`, `check_pricing.py --evm-reader-dir …` | all exit 0 |
| `rebuild_public.py --compare-private debt.json coverage.json` | `private_debt_and_route_aggregates_match: true` |
| `python3 -m unittest discover -s scripts` | 26 OK, no skips. Also OK when run from outside the repository root |
| `node --test <run>/*.test.mjs` from the repository root | 9 pass, 0 fail, 0 skipped |
| Same `node --test` from `scripts/` | 4 pass, 5 skipped, exit 0, with the inputs present. See the code gap |
| `debt.json`, `coverage.json` vs the earlier verification outputs | byte-identical |

### Independent checks

- **Route split.** I recomputed it from the per-route `control_classes` in the replayed `coverage.json` without using `rebuild_public.py`. A route counts as a stock rule if it has an anchor, reserve-validation or acceptance tag, as ratio-only if it has only the absolute pair-ratio tag, then unknown, then none. The result is 15 / 4 / 1 / 25 of 45. The 25 are Aave 8, Base direct 9, Midnight 3, Ethereum direct 1 and Ethereum selector 4. This matches the RESULTS table and the METHOD definitions.
- **MAG7 stock-only eligibility vs allocation.** I re-read the Spoke at block 62,656,321 with viem over keyless PublicNode. The block hash matched. `getReserveCount()` = 9. Reserves 0–6 and 8 are `0xb200…` B20 stock tokens with factors 7,800 / 7,300 / 7,600 / 6,500 / 7,900 / 7,000 / 6,500 / 5,500 bps. Reserve 7 is Base USDC `0x8335…2913` at factor 0. All nine are at dynamic key 0. The pinned Aave V4 `Spoke.sol` (`c1856d5`) starts keys at 0 and increments on add. `_validateUpdateDynamicReserveConfig` requires `collateralFactor > 0` on any in-place update, so USDC's key 0 was created at 0 bps. Health accounting counts a reserve only if its factor is above 0. Stock-only collateral eligibility for the 8,272,284.261566 USDC therefore holds at the pin. RESULTS, HANDOFF and Draft 2 correctly leave per-stock and per-borrower allocation open.
- **Arithmetic.** With 50-digit `Decimal`, 151.53047041 / 0.99987619 = 151.549233720627. The gap is 0.018763310627 USDC, or 1.238253 bps, so "about 2 cents" is a fair rounding. The README table sums are 16+3+1+5+4 = 29 keys and 5+0+1+5+4 = 15 at ≥100 units. The six pooled keys are Aave 1 and Kamino 5. The control widths (200–500 bps spot/TWAP, USD 10–30 GLXY and USD 3.00–10.32 FWDI bands, 2 h / 72 h selector challenges, USD 1.04 cap, 0.97–1.00 debt band) match SOLANA-PRICING and EVM-TRUST.
- **Historical attribution.** The Edel syndication record for status 2072154468058022033 is dated 2026-07-01T03:04:58Z, author `edeldotfinance`. Its text reads "manipulation of the wrapped xStocks exchange rate between wGOOGLx and GOOGLx, causing wGOOGLx collateral to be valued at approximately 78x its" and is truncated there. The full note body is not in the keyless response. RESULTS and SOURCES quote this correctly and credit the "should have been worth" comparison to CoinDesk. Draft 5 does not. The Ostium and Galaxy text is unchanged since round 1, which verified it.
- **Post kit.** I checked `twitter-text@3.1.0` with each draft's actual URL: 268 / 263 / 224 / 255 / 241, all valid. All five anchors appear on the public GitHub RESULTS page.

## Challenges to the conclusions

1. **"Pass through" is the right headline.** It is fair only because METHOD excludes basic validity checks such as a positive answer, and RESULTS says so. Keep that qualifier next to the claim in any public summary.
2. **Eligibility is not allocation.** The MAG7 result shows that only stocks could count as collateral at the pin. It does not show which stocks back the debt, the collateral mix when loans were made, or recoverability. The repo keeps that distinction everywhere I checked. Draft 2 keeps it too.
3. **The brief was revised in the reviewed commit.** The original asked "who can change each input … what the timelock is". The revision asks for institutions, roles and verified delays, and excludes live signer or operator mapping. That matches the instructions for this round, so completeness is scored against it. Effective upstream delays remain the main open item for a risk reader, as noted under usefulness.

**Private-disclosure gate.** The gate in BRIEF.md is preserved and HANDOFF records that it was not triggered. Nothing I read or re-read warrants it. A passive scan of the tracked files at this head found no local paths, email addresses, credential patterns or historical input bytes. Commit identities are a GitHub noreply address and a neutral history identity. These review files name no private paths or identifiers.

## Residuals not counted against the project

- Posting, and design approval of any future card, belong to Rahil. The MIT license, the public repository and the narrower public replay scope are already accepted.
- Exact historical replay stays local because the historical Solana bytes and dated API captures can't be fetched again and lack redistribution rights.
- Offchain publisher internals, signer sets, redemption-rate methods and per-account execution delays are outside public state or outside the brief.

## Path to 10

Every fix is in the `QUALITY.json` gaps and owned by an agent:

1. Re-attribute Draft 5's comparison and lead Draft 3 with its claim.
2. Name upstream price setters in the README lead and plain-word the anchor line.
3. Remove the stale dynamic-key hedge and align the METHOD wording.
4. Script and test the MAG7 eligibility reads in `--fetch`.
5. Add a strict no-skip mode for the exact replay.
6. Update the HANDOFF, STATE and PUBLICATION head references to `f9d2641`.
7. Optionally add the account-independent AccessManager delay bound, through the disclosure gate.

# Round 2 (historical)

- Rubric: v1
- Reviewer: claude-opus-5-5. The builder was GPT-6.2 Sol, so the reviewer is from a different model family. This was a fresh pass that did not rely on the round 1 conclusions.
- Reviewed HEAD: `b7412fd715096c433ada987ea4d5ea889d692026`, clean tree
- Reviewed at: 2026-11-27T04:13:27Z

The reviewer wrote only `QUALITY.json` and this file. No commit, push, transaction, outreach, key, paid API, timer, Tenderly or subagent. The only network reads were the documented keyless Base archive calls, one public Edel statement record, and the documented spot check. There was no probing, simulation or enumeration of exploitable behaviour.

## Scores

| Dimension | Score | Why |
| --- | ---: | --- |
| Answer | 8 | The lead is now a count (15 of 45 routes with a stock-side check, 4 with a ratio bound, no verified waiting period), with a glossary line. It still leads with the minority and uses "anchored or screened". It never states plainly that 25 of 45 routes take the published stock price with no lending-side check, and "screened" groups 2–5% deviation checks with wide absolute bands. |
| Evidence | 9 | Every number I recomputed matched the replay or a pinned read. Layers are kept apart, and limits sit beside claims. Edel, B20 and Ostium are fixed. One remaining issue: the README says the public checkout "reproduces the principal counts" when it re-sums authored aggregates. Only five values are independently re-read. |
| Reproducibility | 9 | Clean public export: status, fetch and the 3 public tests pass. Clean export plus authorized inputs: 23/23 checksums, a byte-identical inventory, all replays, private reconciliation, and 23 Python + 9 Node tests pass. Outputs are byte-identical to the earlier private verification run. In a public clone, the fixture tests error or fail instead of skipping. The narrower public replay is Rahil's scope decision and is not scored. |
| Usefulness | 8 | Prior art is named with a stated delta. The cross-venue, pinned control-class and debt tables (15 of 29 keys at the 100-unit floor) go beyond single-venue assessments and provider docs. Controller types for immediate-effect roles remain open. The MAG7 8.27M may be attributable to stock collateral as a whole, which would be a stronger figure than "pool total". |
| Completeness | 8 | All brief deliverables exist, including 12 pattern diagrams, both incidents, the trust tables and read-only readers. "Who" now reaches institution, procedure and one pinned delay (86,400 s). Several roles still stop at role names. |
| Documentation | 8 | The required files are present and agree on 23 / 29 / 45 / 15 / 15 / 4 / 25 / 8 and on the test counts. There is small drift: HANDOFF's "working tree" line, the docs index entry for this file, and mixed pre-repair counts in PUBLICATION. The prose is still dense in places. |
| Post kit | 7 | Text-only, so the 20-words-per-card rule holds trivially. Lengths are 216/224/255/223/219, under 280 with one URL, and match HANDOFF. Drafts 1–3 each carry one claim. No draft carries the headline answer. Draft 5's takeaway can't be checked. Draft 4's "its wrapper exchange rate" misattributes Edel's "wrapped xStocks exchange rate", and "78×" has no reference value. |
| Code | 8 | Round 1 gaps are closed: debt thresholds, decimals, duplicate and unknown-asset rejection, Solana owner/size/discriminator/missing-account rejection, fetch block mismatch and ABI rejection. The Kamino control tag is guarded by decoded reserve config and fails closed. `route_controls.classify`, which drives the headline, has no direct test. Fixture tests don't skip cleanly. |

**Overall = min = 7**, capped by the post kit.

## What I ran

I made two clean exports with `git archive b7412fd | tar -x`. In one I put nothing. In the other I copied the authorized original inputs into the ignored `data/evidence/2026-11-26/`. I installed Node dependencies by linking an existing install whose `package-lock.json` is identical to the tracked one (viem 2.58.7). The environment was Python 3.14.8 and Node 24.22.0. The private replay ran under the shared workload gate.

### Public tree, no original inputs

| Command | Result |
| --- | --- |
| `python3 scripts/rebuild_public.py --status` | exit 0. 23 initial / 29 markets, 45 routes, 15 stock-side, 4 ratio-only, 25 none, 1 unknown, 15 keys ≥100, 8 Morpho <1, NVDAc delta 0.01876331 USDC (1.238253 bps). 22 files listed `ORIGINAL_FILE_UNAVAILABLE`, inventory `PROJECT_REBUILD_REQUIRES_PRIVATE_INPUTS` |
| `python3 scripts/rebuild_public.py --fetch` | exit 0. Base block 62,656,321, hash `0x5003…3b5c`, timestamp 2026-11-26T19:33:59Z. Five values equal both the manifest hashes and analysis.json: Blue raw price, MAG7 NVDAc and USDC legs, MAG7 debt 8,272,284.261566 USDC, Level 1 delay 86,400 s |
| `python3 -m unittest discover -s scripts -p test_rebuild_public.py -v` | 3 OK |
| `python3 -m unittest discover -s scripts -v` | 9 run, 7 errors (FileNotFoundError on the ignored inputs). See the reproducibility gap |
| `node --test evm/*.test.mjs` | 7 tests, 4 pass, 3 fail (input-dependent) |

### Clean export with authorized original inputs (README "Exact historical replay")

| Command | Result |
| --- | --- |
| `sha256sum -c ../../../evidence/2026-11-26/SHA256SUMS` | 23/23 OK |
| `count_markets.py`, then `--inventory` and `cmp` | lower bound 23 (ETH Blue 4, Base Aave V4 1, Base Blue 11, Jupiter 4, Kamino 3). Inventory byte-identical |
| `check_coverage.py`, `check_coverage.py --debt-size` | exit 0. 29 keys, 8 <1, 14 <100, 15 ≥100. Asset totals match RESULTS |
| `read.mjs --replay`, `supplemental.mjs --replay`, `solana_pricing.py --replay`, `solana_supplemental.py --replay` | all exit 0 |
| `check_pricing.py --evm-reader-dir …` | 29 markets, 45 routes. Control counts equal analysis.json |
| `rebuild_public.py --compare-private debt.json coverage.json` | `private_debt_and_route_aggregates_match: true` |
| `python3 -m unittest discover -s scripts -v` | 23 OK |
| `node --test …/*.test.mjs` | 9 pass, 0 fail |
| `debt.json` and `coverage.json` vs the builder's earlier private verification outputs | byte-identical |
| `bash scripts/evm/cast-check.sh regularSession 0x1e2b…0b02 0xa035b1fe` (curl path, no Foundry) | block hash and result match. The value decodes to 143.58419809 USDC per NVDAc, the RESULTS regular-session quote |

### Independent arithmetic

I recomputed these with Python `Decimal` at 50 digits:

- **All 29 per-key debt amounts** against the RESULTS table. The 8 Morpho keys below 1 are 0.932244, 0.910000, 0.900613, 0.910000, 0.000993, 0.010659, 0.000992 and 0.150000. The 5 Base Blue keys at or above 100 are 363.29, 4,868.02, 3,110.59, 500.37 and 5,666.60. The Jupiter roundings are 266,145.55 → ≈266,100, 303,682.75 → ≈303,700, 153,590.38 → ≈153,600 and 26,165.74 → ≈26,200. The Kamino USDC pools sum to 9,814,399.242065.
- **NVDAc.** 151.53047041 / 0.99987619 = 151.549233720627. The gap is 0.018763310627 USDC, or 1.23825 bps. Draft 2's "about 2 cents" is a fair rounding.
- **Unresolved oracle.** `floor(1e34 × 15153047041 / 99987619)` = `1515492337206269508227813685612415673`, which is exact.
- **Ages.** GLXY 4,267,030 s = 49.39 days, so "about 49.4 days" is correct.
- **Drafts.** The weighted lengths, with one 23-character URL, match HANDOFF.

### Public-source check

The Edel syndication record for status 2072154468058022033 is dated 2026-07-01T03:04:58Z. Its text reads "manipulation of the wrapped xStocks exchange rate between wGOOGLx and GOOGLx … approximately 78x". RESULTS and SOURCES quote this correctly. Draft 4 does not.

### Classification audit

- The control tags come from `route_controls.classify` by pattern. Kamino routes get `stock_reserve_validation` only after `check_pricing.py` confirms that each stock reserve has a positive heuristic band (lower < upper), a spot-age limit and a spot/TWAP deviation. A mismatch raises.
- The anchor tag requires cap == floor on the stock composite.
- The Kamino debt band must be exactly 0.97–1.00.
- The 15 / 4 / 25 / 1 split recomputes from the per-route output.
- The definitions in METHOD#route-control-classification match the code.

## Challenges to the conclusions

1. **Minority framing.** The strongest supported plain statement is the full split: most routes (25 of 45) take the publisher's stock price as-is at the lending layer, and none had a verified waiting period. Leading with 15 is accurate but undersells the finding.
2. **"Screened" spans very different strengths.** Spot/TWAP deviation checks of 200–500 bps act as short-horizon jump screens. The absolute heuristic bands can be wide, such as 10–30 USD for GLXY and 3.00–10.32 USD for FWDI. The headline should give that range so "screened" doesn't read as tight.
3. **The MAG7 debt may be stock-backed in aggregate.** The pinned reserve list is eight stocks plus USDC with a 0 bps factor. If dynamic keys don't change that, the 8.27M USDC is borrowed against stock collateral only. That is the most useful single size figure in the project.
4. **Verification levels in public output.** The public tree supports three levels, and the README should label them: pinned RPC re-reads (the NVDAc comparison, MAG7 debt, the 24 h delay), arithmetic over authored aggregates (every count), and private exact replay (discovery and Solana).
5. **Controller types.** These are the most decision-relevant missing fact for a risk lead. They must go through the private-disclosure gate before any public text, and should be published as types and delays, not signer identities.

The private-disclosure gate in BRIEF.md is preserved. HANDOFF records that it was not triggered. I found nothing in the tracked files or in my own checks that warrants it. My passive scan of tracked files found no private paths, email addresses or credential patterns. Commit identities use a GitHub noreply address.

## Residuals not counted against the project

- The exact public replay limit is awaiting Rahil's scope decision. The historical Solana bytes and dated API captures have no public historical source.
- Posting, the choice of public evidence URL, and design approval of any image belong to Rahil. The MIT license and GitHub publication by Astra after the gates pass are already authorized.
- Offchain publisher internals, signer sets and redemption-rate methods are not observable from public state.
- The unresolved Morpho NVDAc oracle is presented as a correspondence at the pin, not as an explanation of how it works.

## Path to 9–10

Every fix is in the `QUALITY.json` gaps, and all are owned by an agent:

1. Put the headline in the post kit and fix Draft 4's Edel attribution.
2. Rewrite the README lead as the full plain split, with the range of check widths.
3. Add controller types and delays through the disclosure gate.
4. Settle MAG7 aggregate stock attribution.
5. Label public verification levels.
6. Add `classify` tests.
7. Make fixture tests skip cleanly.
8. Fix the three documentation drift items.

# Round 1 (historical)


- Rubric: v1
- Reviewer: claude-opus-5-5. The builder was GPT-6.2 Sol, so the reviewer is from a different model family.
- Reviewed HEAD: `b9f74ac8e85d1d60964c01d0d92d7aa8f5a554ed`, clean tree
- Reviewed at: 2026-11-27T03:35:04Z

This review covers the original private tree and its bundled inputs. The [publication audit](PUBLICATION.md#history-and-originals) maps that commit to its rewritten counterpart. The equivalent rewritten commit has a different tree. Scores and observations below remain historical.

The reviewer wrote only `QUALITY.json` and this file. No commit, push, transaction, outreach, paid key. No subagents.

### Scores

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

### What I ran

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

#### Independent arithmetic

I recomputed these with Python `Decimal` at 50 digits:

- **Aave cross quotes.** USD price ÷ 0.99987619 for all eight reserves matches the RESULTS column to 8 dp. RESULTS truncates; I round, so AMZNc, GOOGLc, TSLAc and SPCXc differ by 1e-8.
- **Unresolved NVDAc oracle.** `floor(1e34 × 15153047041 / 99987619)` = `1515492337206269508227813685612415673`. This is exact.
- **TSLAon selector deviation.** (382.115 − 381.825) / 382.115 = 0.0758933828821166%. This is exact.
- **Morpho raw-unit scaling.** The scale is `1e36 × 10^(loanDec − collDec)` with an 8-decimal feed: 8-decimal stock to 6-decimal USDC gives ×1e26, read back ÷1e34, and 18-decimal STRCon gives ×1e16, read back ÷1e24. This matches METHOD and RESULTS.
- **SNDK.** 613.403070 / 76.67538 = 8.0000004 shares per token.
- **Kamino stored cross quotes.** 3.385487328088 × 0.99985310 = 3.38499 and 21.048111967648 × 0.99985310 = 21.04502. Both are exact.
- **Kamino Scope cross quotes.** 3.415 / 0.99985008 and 12.05 / 0.99985008 match.
- **Debt counts.** Recounted per key from the replay output.

#### Live read-only spot checks

These were keyless JSON-RPC calls with curl. Each one compared the block hash and the `eth_call` result against the snapshot at the saved pin:

- Base PublicNode, block 0x3b45570 (regular-session pin), Aftermarket `0x1e2b…0b02.price()`: hash and result match.
- Base PublicNode, block 62,656,321, unresolved NVDAc oracle `0xe0ae…69ea.price()`: hash and result match, and the value equals the floor expression above.
- Ethereum PublicNode, block 26,501,494, selector `0x4d2e…e6c8.price()`: hash and result match.

#### Public-source spot checks

These were ordinary GETs:

- **Edel.** The X syndication record for status 2072154468058022033 is dated 2026-07-01T03:04:58Z. Edel attributed an approximately 78-fold collateral valuation to manipulation of the wrapped xStocks exchange rate. The repo's attribution of the wrapper layer is correct, but its wording is softer and leaves out the magnitude.
- **Galaxy Research (July 17).** Galaxy estimated the gross withdrawal at USD 23.75 million and attributed the incident to compromised signing credentials. This matches RESULTS.
- **Base B20 multipliers doc.** The documentation describes the deprecated immediate update as an emergency override that clears any pending update. The repo omits this qualifier.
- **Chainlink Ondo methodology.** At most 1% per 24-hour period for routine updates, a 24 h advance schedule, and a 30 min minimum before unpausing. This matches EVM-TRUST, which correctly separates the pinned STRCon 200 bps value from the docs' 1%.
- **CoinDesk.** HTTP 429. The CoinDesk attribution was not re-verified in this round.

### Challenges to the conclusions

1. **The count overstates usage unless size sits beside it.** 8 of 19 Morpho keys carry dust: 0.000993, 0.000992 and 0.010659 USDC, and several around 0.9, consistent with seed borrows. The disclosure is honest. But the README and Draft 1 talk about size only for Morpho. The large pools (Aave 8.27M USDC pooled, Opening Bell 3.52M outstanding, Jupiter vaults) never appear in a size table. A materiality-floor count, roughly 15 of 29 keys at ≥100 units if every non-Morpho key clears it, is the version a risk lead would quote. It needs computing, not estimating.
2. **"Who" means role names, not holders.** The trust tables are accurate about mechanisms. A risk lead's first question is "which address, and is it a Safe, a timelock or an EOA?", and that is answerable from public view functions at the existing pins. Deferring it (DECISIONS #10) leaves the brief's "who" and "what timelock" mostly open.
3. **The one-line answer should be a count, not a list.** The trust tables support a single structural statement: where bounds and delays sit (issuer multiplier, feed selection, debt quote) and where none sit at the lending layer. The README lists three examples instead.
4. **Incident framing.** The Edel case should use Edel's own characterization and its ~78x figure at the issuer-statement layer. It now reads as if no magnitude exists.
5. **The GLXY stored mark (21.05) is far from the current Scope product (12.05).** SOLANA-PRICING explains this adequately: the stored mark is 4,267,030 s (~49 days) old with the stale flag set. RESULTS line 172 states only "older timestamps". I am not asking for further investigation. I note only that RESULTS should carry the age or stale flag next to the number so it doesn't read as a mispricing.

I made no attempt to probe, simulate or enumerate exploitable behaviour. The private-disclosure gate in BRIEF.md is preserved as written: `data/` is empty, and nothing I read in the tracked files appears to warrant it. Only the builder can confirm the gate outcome, which should be written into HANDOFF.

### Residuals not counted against the project

- Posting, the choice of public evidence URL, making the repo public, and image design approval belong to Rahil.
- Offchain publisher internals (Chainlink and Pyth signer sets, the Ondo and Superstate rate methodologies) are not observable from public state. Leaving them open is correct.
- The unresolved Morpho NVDAc oracle (`0xe0ae…69ea`) has no verified source. Its exact-match observation is presented honestly as correspondence, not mechanism.
- Solana historical replay depends on saved finalized bytes, because the public RPC serves only current state. This is documented.

### Path to 9–10

The fixes are listed in the `QUALITY.json` gaps, all owned by an agent:

1. Rewrite the post kit around one claim each.
2. Add a cross-venue debt-size table and a materiality-floor count.
3. Add a prior-art section that states the delta.
4. Add a pinned EVM role-holder and delay table.
5. Write a count-based one-line answer.
6. Fix the Edel and B20 wording, and relabel the Ostium mirror.
7. Add debt-size and decoder-rejection tests.
8. Record the disclosure-gate outcome in HANDOFF.
