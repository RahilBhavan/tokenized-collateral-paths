# Kill-test results, 2026-11-26

**Continue broader coverage.** The offline count verifies at least **23** independently configured lending markets with individual-stock token collateral against a threshold of **5**. Aave V4, Kamino and Jupiter Lend alone contribute **8**. The branch decision holds with the entire Morpho sample omitted.

| Venue | Chain | Markets | Qualifying collateral in this sample |
| --- | --- | ---: | --- |
| Morpho Blue | Ethereum | 4 | TSLAon against USDC or USDT in four independently keyed configurations |
| Morpho Blue | Base | 11 | Eight Coinbase stock tokens across isolated USDC markets, including SPCXc |
| Aave V4 | Base | 1 | Eight Coinbase stock reserves in the MAG7 Spoke, including SPCXc |
| Kamino | Solana | 3 | The xStocks, Sentora xStocks and Backpack lending markets |
| Jupiter Lend | Solana | 4 | TSLAx and NVDAx, each in separate USDC and JupUSD borrow vaults |

The commands `python3 scripts/count_markets.py` and `python3 scripts/count_markets.py --inventory` reproduce these totals and list the full IDs, collateral role, debt asset and evidence status. The `frozen inventory` retains all evaluated route rows. See the [method](METHOD.md) for pins and inclusion rules.

## Pooled market IDs

| Venue | Pool or borrower-facing Spoke | Stock routes counted within the pool |
| --- | --- | --- |
| Aave V4 | `0x17905db0e4a3514467539956c084180616ae7b8d` associated with Equities Hub `0xa4d5947eb727a052bae69c593ffc84247ec9864e` | AAPLc, AMZNc, GOOGLc, METAc, MSFTc, NVDAc, SPCXc, TSLAc |
| Kamino xStocks Market | `5wJeMrUYECGq41fxRESKALVcHnNX26TAWy4W98yULsua` | AAPLx, CRCLx, GOOGLx, HOODx, MSTRx, NVDAx, TSLAx |
| Kamino Sentora xStocks Market | `8BNUWRSibVasaAmhYpBCFpGgMisGKfVAf9ho3Cmf6vjr` | NVDAx |
| Kamino Backpack Market | `4iRHKGsTq3e4uut6e4PfyV9AEbNuXaMu9JaSP378p9qy` | MU, SKHY, SNDK |

Coinbase supplies token identity and issuance evidence. The loans count under the lending protocols. Kraken's xStocks Vaults deploy collateral into Kamino; the Kraken, Veda and Sentora labels do not add lending markets. Some isolated markets carry very little debt. The count weighs a verified market key once, irrespective of size.

## Negative evidence and open leads

| Lead | Evidence at the snapshot | Treatment |
| --- | --- | --- |
| Aave V3 Base | The pinned reserve list lacks all ten Coinbase stock tokens in the Base registry. | Bounded negative for this pool. |
| Aave V4 Base expansion | AMDc, MSTRc, NFLXc, NOWc, ORCLc and PLTRc were proposed. Their token addresses are absent from the complete pinned MAG7 reserve list. | Bounded negative for those six listings at the pin. |
| Morpho Blue | The symbol search surfaced unrelated or identity-unconfirmed collateral, a TSLAc debt-only route and an unfunded TSLAc collateral configuration. Ondo's Morpho launch covered SPYon and QQQon, which are ETFs. | Excluded or unresolved at the specific IDs. Unsampled direct tokens and wrappers remain open. |
| Kamino | METAx has status 2 and zero deposit cap in the sampled xStocks market. Backpack SPCX has a positive LTV and zero outside-group borrow limit. | METAx fails the inclusion rule. The elevation-group route for Backpack SPCX is open. The pool qualifies via other verified stocks. |
| Euler | Ondo announced live historical support. The dated Euler app marks the Sentora TSLAon/PYUSD pair deprecated. The pinned lender vault reports zero TSLAon borrow LTV with some existing aggregate vault debt. | Bounded negative for new borrowing power through this pair. Other vaults remain open. |
| Teller | Teller's public tables report stock collateral on Base and Ethereum, including AAPLc and TSLAon. Rows aggregate pool terms and the documented pool API requires a key. | Public eligibility lead. Canonical funded pool IDs still need keyless onchain verification. |
| Loopscale | Keyless quotes for NVDAx or TSLAx against USDC returned empty arrays for six exact requests. Permissioned strategies are omitted without a borrower wallet. | No offers in the sampled responses. Other durations, principal mints, strategies and current onchain eligibility remain open. |
| Spout | The issuer and venue describe an Ondo integration at launch. The public app returned HTTP 403 from the collection environment. | Launch and eligible pool IDs remain open. |
| TermMax | The BNB Chain app advertises Ondo collateral. Its visible filtered view returned no market rows. | Market IDs, liquidity, maturities and the bStocks lead remain open. |
| Zodial, Nest, Loopr | Zodial documents portfolio lending, and its public posts claim Backpack collateral. A directory lists Nest, while Loopr shows stock loops. | Open pending canonical market IDs, issuer mint matches and supported debt routes. |
| Edel Finance | Current Canton docs describe stock margin as planned. The historical wGOOGLx news lead was inaccessible from the collection environment. | Current product documentation is negative for stock margin. Historical market identity and live eligibility remain unverified. |
| Ostium | Official docs describe perpetual trading. Galaxy's historical account is secondary research. | Outside the lending count. The incident is a reference lead for a later slice. |
| Other adjacent products | Aerodrome trading, Backpack's centralized portfolio margin and OKX's offer to lend stock tokens describe different roles. | No qualifying stock-backed onchain lending pool established from those materials. |

The open items above do not reduce the verified lower bound. See [sources](SOURCES.md) for the endpoints and coverage evidence.
