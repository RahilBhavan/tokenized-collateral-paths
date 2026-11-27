# Publication audit

## History and originals

Only `main` is intended for publication. The nine original main commits were rewritten before any push. The original base `b7b387aa195f894f933c89e04c328d8a1d67788f` maps to `a82c7e741a0105ddc3aac6dac42f817b8cf4b555` before the publication-prep commit. Before round 1, `b9f74ac8e85d1d60964c01d0d92d7aa8f5a554ed` was the exact tree reviewed by Opus. Its rewritten counterpart is `00b8054fdd377926599bbd03f7197847fe0756f7`. The original score and reviewed SHA remain in QUALITY.json. The sanitized tree has different contents.

The original refs were bundled with `git bundle create … --all` and checked with `git bundle verify`. The original tree, checkpoint refs, full mapping and all 23 original inputs remain available privately. Use a bundle created with `git bundle create candidate.bundle main` to review the publication ref in isolation. Publish only the revalidated main tip.

## Rights and provenance

- **Third-party prose and source code.** Removed the captured address-book excerpt with the issuer identity snapshot. Retained upstream source references and recorded digests. No third-party documents, code files or ABIs are vendored. The readers encode the interface signatures and offsets needed to read the cited deployments. The historical review retains its findings with the source quotations paraphrased.
- **Venue, issuer and pricing data.** Removed the dated API projections, governance-address projection and Pyth catalog projection. No affirmative grant was established for redistribution of these exact artifacts. Provider documentation describes access and licensing separately. [Morpho API reference](https://docs.morpho.org/api/) · [Kamino terms](https://kamino.com/terms) · [Pyth data licensing](https://www.pyth.network/price-feeds?cluster=mainnet-beta)
- **Chain responses and derived inventory.** Removed all saved EVM responses and Solana account bytes from the public ref. The bundle mixes archived chain state, oracle data and venue metadata. The generated inventory depends on those inputs and is rebuildable locally. Selected findings, class counts and debt bins are original analytical outputs. The public rebuild checks their arithmetic and optionally fetches five fixed Base observations from the upstream RPC. [Evidence manifest](../evidence/README.md)
- **Dependencies.** The npm lockfile is registry metadata. Install obtains viem and transitive dependencies from the registry under their own terms. The checkout contains the project's code and original analysis. MIT applies to project code only. Analysis and third-party materials carry no new license grant from this repository.

Each input has a file digest, access date and source URLs or rebuild command in the [provenance register](../evidence/2026-11-26/provenance.json). Solana account RPC and venue endpoints provide current observations. The original historical batches are required for exact replay. Exact raw-input replay from a public checkout remains blocked. Rahil approved the narrower public replay scope on 2026-11-27. The main-only history scan, integrity check, live public replay and tests passed before the first push.

## Passive security and privacy review

Enumerated refs, commits and paths with `git for-each-ref`, `git rev-list --all` and `git ls-tree -r`. Used `git cat-file --batch-all-objects` to check all 39 original commits, 44 trees and 110 blobs, including decompressed gzip inputs. Reviewed credentials and key-bearing URL patterns, email, identity fields, file paths, provider hosts and private infrastructure. Categories found in the original history were Git identities, coauthor metadata and local infrastructure references. The original objects stay private. Public chain identifiers and the intentional portfolio footer are included as public references.

Read the research documents, review artifacts and read-only code for the disclosure gate. The passive pass did not identify material that triggered it. The local disclosure path is ignored. No live state calls, probing or attack development were performed for this slice.

## Pre-repair local verification

Validation uses a scratch clone of a main-only bundle. The [README commands](../README.md#run-it) cover the fixture-free checks and the full offline replay with the saved inputs. The publication scan enumerates every object reachable from main in the clean clone. Check Git integrity with `git fsck --strict --full` and tree whitespace with `git diff --check`.

| Check | Result |
| --- | --- |
| Main-only bundle, clean clone, object scan and `git fsck --full --strict` | Passed. No private paths, saved capture blobs, email addresses or credential-pattern hits in the candidate history. |
| README installation and fixture-free checks | `npm ci` installed 13 packages. Two Python and four Node tests passed on the unhydrated clone. |
| README checksum and full replay commands | 23 of 23 files matched. Inventory, coverage, debt-size and the four price replays all completed offline. The pricing join returned 29 market keys and 45 routes. |
| `python3 -m unittest discover -s scripts -v` and `node --test "$evm_run/"*.test.mjs` | 13 Python and nine Node tests passed with the local inputs restored. |
| Eight replay outputs compared with `cmp` against an archive of original main | Byte-identical for the inventory, expanded coverage, debt size, two EVM reports, two Solana reports and the coverage join. |
| Markdown relative links, `bash -n scripts/evm/cast-check.sh` and `git diff --check` | Passed. The Foundry live spot check was outside this passive slice. |

Local verification used Python 3.14.8, Node 24.22.0 and npm 11.20.0.


## Round 1 candidate verification

The public repeatable result is narrower than the private replay. A clean checkout rebuilds totals, control counts, the materiality threshold and the same-block NVDAc comparison from authored analysis. Five Base values can be fetched from the public archive RPC and checked without original snapshots. [Public replay and original input status](../evidence/README.md)

Before any publication, revalidate the final main tip in a clean main-only clone. Repeat the history and passive security/privacy scans, the publication rights review, checksums and the local tests. Preserve the ignored private-disclosure path. Astra alone holds conditional GitHub publication authority. Exact public reconstruction of the unavailable historical inputs remains an explicit gate unless the narrower replay scope is accepted. X drafts and a public evidence URL remain Rahil’s decision.
