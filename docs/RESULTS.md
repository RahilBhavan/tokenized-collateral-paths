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

## EVM pricing results, 2026-11-26

The read-only replay covers all **15 Morpho markets** and the **one Aave V4 MAG7 Spoke** in the verified inventory. Verified source explains **14 Morpho paths** and all **eight Aave stock reserve paths**. The remaining Morpho market has a pinned quote with an unresolved implementation. A second Base block captures a regular-session quote for the Aftermarket market that returned a typed error at the inventory pin.

- **Same feeds, different loan quote.** Nine Base Morpho markets use the same eight stock feed addresses as the Aave Spoke. The Morpho V2 adapters treat one USDC as one USD. Aave independently valued USDC at **USD 0.99987619** at the Base pin, below the debt source's **USD 1.04** cap. Consequently one NVDAc had a Morpho V2 quote of **151.53047041 USDC** and an Aave USD cross quote of **151.54923372 USDC** before risk weighting.
- **Feed selection has a distinct delay.** Both Ethereum oracle selectors use the calculated TSLAon/USD leg as active primary. Each returned **381.825** in its loan token. The Ondo API-labelled backup returned **382.115**. Deviation was **0.0758933828821166%** relative to the backup, below **2%**. Neither selector had an active challenge or heal. The selectors have different challenge/healing periods. Their source also provides immediate read fallback if the selected leg reverts.
- **Multipliers are already in the published stock answer.** Coinbase's registry showed four non-unit multipliers across the eight reserves and eight clear publication-pause flags. The provider describes the Coinbase answers and the calculated Ondo answer as USD per raw whole token inclusive of the issuer's shares-per-token ratio. The lending adapters use that answer once. Ondo's TSLAon `sValue` was **1.0**, unpaused, with no pending value. Both Ethereum adapters take whole-token USD answers and have no ERC-4626 conversion in the price path.
- **None of the sourced lending paths uses an external ERC-4626 collateral wrapper.** The Aave Hub converts internal supply shares to underlying token amounts during position valuation. The Aftermarket route tests the live B20 multiplier as a status guard while consuming a token-level price already adjusted by the feed.

Sources and verification are in the [method](METHOD.md#evm-pricing-and-governance-method), [trust table](EVM-TRUST.md), [pattern diagrams](EVM-PATTERNS.md), and `raw reads`. All numerical rows below come from the offline `--replay` report. Short IDs identify the rows for readability. The inventory and replay contain full IDs and addresses.

### Morpho Blue market quotes

| Chain | Market ID prefix | Pair | Path | LLTV | Whole loan tokens per collateral token |
| --- | --- | --- | --- | ---: | ---: |
| Ethereum | `0x0fa9c07baf…` | TSLAon/USDT | V2 selector | 62.5% | 381.825 |
| Ethereum | `0x46f331182a…` | TSLAon/USDC | V2 selector | 62.5% | 381.825 |
| Ethereum | `0xeffa583f87…` | TSLAon/USDC | V2 selector | 62.5% | 381.825 |
| Ethereum | `0xfb91f18d2b…` | TSLAon/USDT | V2 selector | 62.5% | 381.825 |
| Base | `0x0cc78b1f49…` | GOOGLc/USDC | Direct V2 | 62.5% | 274.34942328 |
| Base | `0x44b343b508…` | METAc/USDC | Direct V2 | 62.5% | 611.74189967 |
| Base | `0x4f9329a87a…` | MSFTc/USDC | Direct V2 | 62.5% | 490.829 |
| Base | `0x91360eea26…` | NVDAc/USDC | Unresolved | 77% | 151.54923372 |
| Base | `0xa3913d896b…` | GOOGLc/USDC | Direct V2 | 77% | 274.34942328 |
| Base | `0xae1a304862…` | AAPLc/USDC | Direct V2 | 62.5% | 355.08359116 |
| Base | `0xb4b42dd66c…` | NVDAc/USDC | Direct V2 | 62.5% | 151.53047041 |
| Base | `0xc819df1685…` | TSLAc/USDC | Direct V2 | 62.5% | 381.825 |
| Base | `0xcca091ada0…` | AMZNc/USDC | Direct V2 | 62.5% | 247.16 |
| Base | `0xce983b9ee6…` | SPCXc/USDC | Direct V2 | 62.5% | 129.185 |
| Base | `0xfef5641f70…` | NVDAc/USDC | Aftermarket | 77% | `PoolTooThin` |

On Ethereum, `0x46f331182a…` and `0xfb91f18d2b…` share the **2 h challenge / 8 h healing** selector. `0x0fa9c07baf…` and `0xeffa583f87…` share the **72 h challenge / 24 h healing** selector. All four use the same two V2 legs. The report records both eight-decimal round answers, their timestamps, both conversion slot pairs and the return in Blue raw-unit scale. The deployed selectors divide by the backup. The current Steakhouse overview describes an average denominator, so the replay follows the two deployed sources.

The unresolved NVDAc oracle returned `1515492337206269508227813685612415673`. It equals `floor(1e34 × 15153047041 / 99987619)` using Aave's Base-pin NVDAc and USDC answers. One exact match establishes correspondence at the pin. The route, control roles and delay remain unverified.

### Aftermarket NVDAc on two ordinary pins

| Base block and UTC date | Contract session / verdict | Feed anchor | Pool quote / eligible depth | Haircut | Morpho `price()` |
| --- | --- | ---: | --- | ---: | --- |
| 62,150,000, Nov 25 15:26:15 | Regular / trusted | 143.58419809 | 144.640554 USDC / USD 8,103.859559 | 0 bps | 143.58419809 USDC per NVDAc |
| 62,656,321, Nov 26 19:33:59 | Holiday / thin | 151.53047041 | 150.874689 USDC / USD 11,005.14087 | 355 bps | `PoolTooThin` |

The contract used the anchor without the pool during the regular-session read. The closed-session read required usable pool corroboration against a **USD 25,000** floor. The regular and holiday freshness budgets were **3,600 s** and **360,000 s**, with divergence bands of **500 bps** and **300 bps**. The holiday **146.151138710445** diagnostic borrow mark is available through `peek()`. The oracle's Blue-facing `price()` returned the recorded typed error. This is a dated valuation observation. Market inclusion comes from the prior inventory's configuration and activity test.

### Aave V4 Base stock reserves

These are the latest reserve configuration values at the pin. A position may carry an earlier dynamic key. The stock price column is the USD answer per raw whole token. Multipliers are shown as raw WAD integers so the exact reported state reproduces.

| Reserve ID | Asset | USD per token | Cross quote in USDC | Factor, bps | Add cap, whole tokens | Issuer multiplier, WAD |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | AAPLc | 355.08359116 | 355.1275595 | 7,800 | 15,000 | `1000500389301980219` |
| 1 | AMZNc | 247.16 | 247.19060466 | 7,300 | 10,500 | `1000000000000000000` |
| 2 | GOOGLc | 274.34942328 | 274.38339468 | 7,600 | 40,000 | `1000377118676784179` |
| 3 | METAc | 611.74189967 | 611.81764881 | 6,500 | 20,000 | `1000313792289598084` |
| 4 | MSFTc | 490.829 | 490.88977706 | 7,900 | 5,200 | `1000000000000000000` |
| 5 | NVDAc | 151.53047041 | 151.54923372 | 7,000 | 45,000 | `1000537939576369481` |
| 6 | TSLAc | 381.825 | 381.8722796 | 6,500 | 14,000 | `1000000000000000000` |
| 8 | SPCXc | 129.185 | 129.20099637 | 5,500 | 37,000 | `1000000000000000000` |

All eight stock draw caps were **0**. The USDC reserve (ID **7**) had a **32,000,000 USDC** add cap and a **21,000,000 USDC** draw cap. Its factor was **0 bps**. This is a single borrower-facing Spoke. A declared reserve factor affects valuation for risk purposes. An add or draw cap limits quantity. The USDC adapter cap limits the debt price used by the Spoke.

The Aave price-source replacement selector mapped to role **400** on the pinned configurator. The [trust table](EVM-TRUST.md) gives the published scope of that role and the separate DAO execution framework. Feed observation timestamps and issuer registry values are available at the same block, but no signed offchain stock print or multiplier-at-report calculation was reconstructed. The feed label and source code establish the observed input interface. Quote arithmetic does not establish offchain market freshness, custody, or redemption availability.

## Solana pricing and governance at slot 474,280,106

The 2026-11-26 Solana replay covers **11 Kamino routes across three pools** and **four Jupiter vaults**. The pricing batch was collected at **20:21:21 UTC**, after the inventory batch at slot **474,271,402**. A separate Jupiter API capture has its own timestamps.

- Kamino’s seven xStocks collateral spot routes in the xStocks pool, plus the Sentora pool’s NVDAx route, take a multiplier-adjusted Chainlink Scope anchor as both cap and floor. The Backpack routes combine a Pyth equity share price with a direct mint multiplier. SNDK’s **76.67538 USD/share** input and roughly **8 shares per base token** produced a stored **613.403070 USD/base token** mark. It was about 19 hours old at the pricing anchor.
- Kamino uses independently priced debt reserves. Stored USDC marks were **0.99985012 USD** in xStocks and **0.99986760 USD** in Backpack. Stored PYUSD was **0.99997278 USD** in Sentora. The three debt routes have separate reserve state and caps.
- Jupiter’s TSLAx and NVDAx caches reproduce the public operate and liquidation quote fields at **382.809000000000** and **151.832858905123** debt base tokens per collateral base token, respectively. Each stock’s USDC and JupUSD vaults share the same equity cache. Per-vault accounting exchange prices differ.
- Effective delays for specific deployed oracle configuration roles and the exact newer Jupiter cache refresh checks remain open. The report distinguishes stored reserve marks, reconstructed cache quotes and separately dated API observations.

[Route-by-route prices, caps, controls, diagrams and unknowns](SOLANA-PRICING.md)
