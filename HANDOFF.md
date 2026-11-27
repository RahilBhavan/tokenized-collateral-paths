# Handoff · 2026-11-26

**DONE for the dated, reproducible survey.** The inventory establishes a lower bound of 29 lending markets and traces 45 stock-collateral routes across Ethereum, Base and Solana. Eight of the 19 Morpho markets had observed debt below one unit of their respective debt token. The count measures eligible markets, and the debt breakdown gives their scale. [Results](docs/RESULTS.md)

## What was proven

- The five-market gate passed with 23 original keys. Expanded discovery added six. Shared borrower pools count once even when they have several eligible stock reserves. The combined replay joins all confirmed keys to price observations. [Method](docs/METHOD.md)
- Different actors control different parts of a collateral mark. Issuers can change shares per token, feed publishers update quotations, and lending venues choose how to value debt and which price inputs to accept. For the direct Base Morpho V2 routes and Aave MAG7, the equity feed already incorporates the Coinbase multiplier. At the same block a direct Morpho NVDAc market assumed one dollar per USDC while Aave used 0.99987619 dollars per USDC. [Controls and prices](docs/RESULTS.md#who-can-change-the-price)
- Edel attributed the historical wGOOGLx misvaluation to the wrapper exchange rate. Ostium attributed its separate BTC/USD derivatives incident to compromised pricing and signing infrastructure. The case studies identify each source and distinguish operator accounts from independently observed chain state. [Cases](docs/RESULTS.md#historical-reference-cases)

## Verification and review

Astra reproduced the saved inventory byte-for-byte, the 29-market and 45-route join, the debt-size breakdown, all 13 Python and nine Node tests, and the snapshot checksums. Selected EVM quotes matched fresh reads at the saved blocks. Claude Sonnet 5.5 independently reviewed commit 6020486 and reproduced both EVM captures. Sol completed the single repair round. Astra reran the checks and verified that all five draft texts fit within 280 weighted characters with one prospective URL. [Reproduction commands](README.md) · [Review decisions](docs/DECISIONS.md)

## What remains unknown

The survey covers the deployments and issuer addresses listed in the method. Open leads include Teller's canonical funded pool IDs. One NVDAc market has a reproducible oracle quote with unresolved implementation details. A separate NVDAc market returned a holiday error and a numeric quote at the regular-session pin. Some deployment-specific administrative delays and offchain publication rules remain unknown. Solana historical replay uses saved finalized account bytes. Jupiter activity also uses separately timed API data. Pooled debt cannot be allocated to individual stock reserves from these observations. [Scope and open leads](docs/RESULTS.md#discovery-bounds-and-remaining-leads)

## Publication and remaining review

The verification described above used the original private inputs. The first rubric review remains open for its separate repair. Astra alone has conditional GitHub publication authority. The public candidate excludes private replay inputs. The passive prepublication pass found no material that triggered the private-disclosure gate. See the [publication audit](docs/PUBLICATION.md) for scope and residual limits.

Rahil retains the decision on any X draft and its public evidence URL. [Five draft posts](posts/DRAFTS.md)
