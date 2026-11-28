# Publication audit

## History and originals

Public `main` was verified at `e128b5a` on 2026-11-27 UTC. The nine original main commits were rewritten before any push. The original base `b7b387aa195f894f933c89e04c328d8a1d67788f` maps to `a82c7e741a0105ddc3aac6dac42f817b8cf4b555` before the publication-prep commit. Before round 1, `b9f74ac8e85d1d60964c01d0d92d7aa8f5a554ed` was the exact tree reviewed by Opus. Its rewritten counterpart is `00b8054fdd377926599bbd03f7197847fe0756f7`. The original score and reviewed SHA remain in QUALITY.json. The sanitized tree has different contents.

A prepublication bundle preserved the original refs and passed `git bundle verify`. The original trees and all 23 historical inputs remain private. The publication scan used an isolated bundle containing only main.

## Rights and provenance

- **Third-party prose and source code.** Removed the captured address-book excerpt with the issuer identity snapshot. Retained upstream source references and recorded digests. No third-party documents, code files or ABIs are vendored. The readers encode the interface signatures and offsets needed to read the cited deployments. The historical review retains its findings with the source quotations paraphrased.
- **Venue, issuer and pricing data.** Removed the dated API projections, governance-address projection and Pyth catalog projection. No affirmative grant was established for redistribution of these exact artifacts. Provider documentation describes access and licensing separately. [Morpho API reference](https://docs.morpho.org/api/) · [Kamino terms](https://kamino.com/terms) · [Pyth data licensing](https://www.pyth.network/price-feeds?cluster=mainnet-beta)
- **Chain responses and derived inventory.** Removed all saved EVM responses and Solana account bytes from the public ref. The bundle mixes archived chain state, oracle data and venue metadata. The generated inventory depends on those inputs and is rebuildable locally. Selected findings, class counts, debt bins and the follow-up cross-tab are original analytical outputs. The public rebuild checks their arithmetic and optionally makes eight pinned Base view calls to the upstream archive RPC. [Evidence manifest](../evidence/README.md)
- **Dependencies.** The npm lockfile is registry metadata. Install obtains viem and transitive dependencies from the registry under their own terms. The checkout contains the project's code and original analysis. MIT applies to project code only. Analysis and third-party materials carry no new license grant from this repository.

Each input has a file digest, access date and source URLs or rebuild command in the [provenance register](../evidence/2026-11-26/provenance.json). Solana account RPC and venue endpoints provide current observations. The original historical batches are required for exact replay. Exact raw-input replay from a public checkout remains blocked. Rahil approved the narrower public replay scope on 2026-11-27. The main-only history scan, integrity check, live public replay and tests passed before the first push.

## Passive security and privacy review

Enumerated refs, commits and paths with `git for-each-ref`, `git rev-list --all` and `git ls-tree -r`. Used `git cat-file --batch-all-objects` to check all 39 original commits, 44 trees and 110 blobs, including decompressed gzip inputs. Reviewed credentials and key-bearing URL patterns, email, identity fields, file paths, provider hosts and private infrastructure. Categories found in the original history were Git identities, coauthor metadata and local infrastructure references. The original objects stay private. Public chain identifiers and the intentional portfolio footer are included as public references.

Read the research documents, review artifacts and read-only code for the disclosure gate. The passive pass did not identify material that triggered it. The local disclosure path is ignored. The historical security pass used local records.

## Historical local verification before Round 1

The pre-repair validation used a scratch clone of a main-only bundle. The [README commands](../README.md#run-it) cover the fixture-free checks and the full offline replay with authorized inputs. The historical scan enumerated every object reachable from main in the clean clone. Check Git integrity with `git fsck --strict --full` and tree whitespace with `git diff --check`.

| Check | Result |
| --- | --- |
| Main-only bundle, clean clone, object scan and `git fsck --full --strict` | Passed. No private paths, saved capture blobs, email addresses or credential-pattern hits in the candidate history. |
| README installation and fixture-free checks | `npm ci` installed 13 packages. Two Python and four Node tests passed on the unhydrated clone. |
| README checksum and full replay commands | 23 of 23 files matched. Inventory, coverage, debt-size and the four price replays all completed offline. The pricing join returned 29 market keys and 45 routes. |
| `python3 -m unittest discover -s scripts -v` and `node --test "$evm_run/"*.test.mjs` | 13 Python and nine Node tests passed with the local inputs restored. |
| Eight replay outputs compared with `cmp` against an archive of original main | Byte-identical for the inventory, expanded coverage, debt size, two EVM reports, two Solana reports and the coverage join. |
| Markdown relative links, `bash -n scripts/evm/cast-check.sh` and `git diff --check` | Passed. The Foundry live spot check was outside this passive slice. |

Local verification used Python 3.14.8, Node 24.22.0 and npm 11.20.0.


## Historical Round 1 candidate verification

The 2026-11-27 UTC review of `b7412fd` ran the three public rebuild tests with `python3 -m unittest discover -s scripts -p test_rebuild_public.py -v`. Both `python3 scripts/rebuild_public.py --status` and `python3 scripts/rebuild_public.py --fetch` passed on a clean export. The full replay with authorized inputs matched all 23 checksums and reproduced the inventory byte for byte. The full suites then passed **23 Python and nine Node tests**. [Round 2 rubric review of the Round 1 candidate](QUALITY.md)

Rahil accepted the narrower replay scope before GitHub publication. The main-only verification and publication rights review apply to the published tip. Keep the private-disclosure gate for future changes.

## Round 2 repair verification

The Round 2 repair was published as `f9d2641` on 2026-11-27 UTC. The third independent review awarded that exact tree **9**. Its public script checked five values, and the separate documented MAG7 reads covered the reserve list and USDC collateral factor. [MAG7 state check](SOURCES.md#round-2-mag7-collateral-attribution)

A clean export passed `python3 scripts/rebuild_public.py --status` and `python3 scripts/rebuild_public.py --fetch`. The fetch verified all five pinned values. The conventional suites reported **nine Python passes and 17 explicit skips**, and **four Node passes and five explicit skips**. A separate run against a present input directory with missing or malformed fixtures failed in both runtimes. [Suite commands](../README.md#run-it)

The authorized local run matched **23 of 23** input checksums and rebuilt the inventory byte for byte. Both EVM replays, both Solana replays, the coverage join, and `rebuild_public.py --compare-private` passed. The join reconciled **29 market keys and 45 routes** with the published aggregates. All **26 Python and nine Node tests** passed without skips. The curl archive spot check, shell syntax check, relative Markdown links and `git diff --check` passed. [Exact replay and optional spot check](../README.md#run-it)

All five X evidence anchors resolved on public main. The drafts weighed **268, 263, 224, 255 and 241** characters including their actual URLs, in draft order. [Length check](../HANDOFF.md#verification)

## Round 3 final repair verification

The original independent reviews scored **5 → 7 → 9**. The independent **9** belongs to published `f9d2641`. The designated publication agent verified the clean export and the authorized replay before publishing repair `946be84`, which followed review-record commit `5535922`. [Original review record](QUALITY.md) · [Public repository](https://github.com/RahilBhavan/tokenized-collateral-paths)

| Context | Verified result |
| --- | --- |
| Fixture-free export | Authored-aggregate arithmetic and eight archive view calls at Base block **62,656,321**. Nine fields matched, including the MAG7 reserve count and USDC address, latest dynamic key and key-0 factor. Python **10 passed, 17 skipped**. Node **5 passed, 5 skipped**. |
| Missing inputs and wrong working directory | Both strict suites rejected the unhydrated export. A present directory with missing fixture files failed in default mode in both runtimes and in strict Node mode. Strict Node also failed from `scripts/` in the authorized checkout. |
| Authorized checkout | All **23** input checksums matched, the inventory was byte-identical, all four pricing replays passed, and private reconciliation matched the debt bins and route controls across **29 market keys and 45 routes**. Strict Python and Node passed **27** and **10** tests without skips. |
| X drafts | All five public evidence anchors resolve. Weighted lengths including the actual URLs were **268, 263, 206, 255 and 252** in draft order. |

Public replay covers arithmetic over authored aggregates and the nine fields from eight pinned Base views. Full MAG7 reserve identity matching uses the separately documented enumeration. The original historical inputs stay local for exact discovery and replay. The passive repair checked only bounded public views and published evidence and did not trigger the private-disclosure gate. [Public evidence scope](../evidence/README.md)

## Follow-up implementation verification

The follow-up working tree was verified locally on 2026-11-27 UTC. The follow-up publication preserves the approved replay scope. Its independent scores are in the round-four and round-five records, **9** on `da759ee` and **9** on `054b961`. An earlier mention of a score-only review of `946be84` had no record and was removed. [Review record](QUALITY.md#round-5) · [Decision](DECISIONS.md#2026-11-27-utc--follow-up-implementation-slice)

| Context | Verified result |
| --- | --- |
| Fixture-free working-tree export | Public status calculation reconciled the cross-tab to **15 of 29** keys. Eight keyless archive views checked nine fields at Base block **62,656,321**. Python **16 passed, 17 skipped**. Node **5 passed, 5 skipped**. Both strict suites exited nonzero with missing-input diagnostics. |
| Python fixture policy | A subprocess test exercised actual discovery with an absent directory, a present directory missing fixtures, and invalid JSON. Default mode skipped the fixture tests for the absent directory, and strict mode gave a directory-level diagnostic. Both modes failed for partial or corrupt fixtures. |
| Authorized local replay | All **23** checksums matched, inventory was byte-identical, and both EVM and both Solana replays passed. Private comparison reproduced the cross-tab, debt bins and route controls for **29 market keys and 45 routes**. Strict Python **33 passed** and Node **10 passed**, both without skips. |
| X drafts | All five linked headings exist on public main. Weighted lengths with URLs were **268, 263, 206, 245 and 252** in draft order. |

Local verification used Python 3.14.8 and Node 24.22.0. The public arithmetic checks the cross-tab total. Rederiving the individual cells, exact discovery and historical pricing requires authorized local inputs. The optional broader archive spot check was outside this pass. [Exact commands](../HANDOFF.md#verification) · [Public evidence scope](../evidence/README.md)

The private-disclosure gate remains in force. The designated publication agent retains publication authority. Rahil decides whether and what to post on X. The kit is text only, and any future card requires his design approval and a maximum of 20 words.

## Round-four repair verification

Verified locally on 2026-11-28 UTC with Python 3.14 and Node 24, through the shared workload gate, before the repair commit.

| Context | Verified result |
| --- | --- |
| Fixture-free export | Authored-aggregate status passed. `--fetch` matched thirteen keyless Base calls (fourteen fields) at block **62,656,321**, including the AccessManager reads. Python **17 passed, 17 skipped**. Node **5 passed, 5 skipped**. Strict Python exited nonzero with the missing-input diagnostic. |
| Authorized local replay | All **23** checksums matched, the inventory was byte-identical and private reconciliation matched. Strict Python **34 passed** and Node **10 passed** without skips. |
| X drafts | Weighted lengths with URLs were **268, 263, 206, 228 and 252** in draft order. The five evidence anchors are unchanged from published `main`. |
| Round-five repair, 2026-11-28 | Fixture-free export: `--fetch` matched fifteen keyless Base calls (sixteen fields) at block **62,656,321**, including the price-source selector's role (**400**) and role 400's admin role (**0**). Python **24 passed, 17 skipped**. Authorized checkout, strict: Python **41 passed**. Draft 4 was rewritten and its weighted length is **242**; the other four are unchanged. |

The cast commands for the AccessManager views in the [source register](SOURCES.md#round-2-mag7-collateral-attribution) were not run because Foundry is not installed on the verifying host. The same calls were run through the public fetch, and the round-five reviewer read the role mapping independently. [Review record](QUALITY.md#round-5)
