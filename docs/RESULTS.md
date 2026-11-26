# Results, 2026-11-26

The survey confirms **29 distinct market keys and 45 stock-collateral routes** across Ethereum, Base and Solana. Each confirmed route has a replayable pricing observation. One Blue implementation remains unresolved despite a pinned numeric quote. A different Blue oracle returned a typed holiday error and has a numeric quote at the regular-session pin. Solana results distinguish stored lending marks from the newer cached oracle inputs.

Of **19 Morpho keys**, **8** had observed debt below one USDC or USDT and **14** below 100. Their nominal sum is **14,708.011870 loan-token units**, combining Blue stored borrow assets with Midnight repayment obligations without USD conversion. Aave’s one Spoke has pooled USDC debt whose collateral mix was unmeasured. [Debt breakdown](#morpho-debt-size-at-the-inventory-pins)

## Who can change the price?

| Observed path | Who controls the input | Observed bound and delay |
| --- | --- | --- |
| Morpho Blue and Midnight V2 | Market creator fixes oracle wiring. Upstream publishers set the feed answer. | The sampled V2 adapters themselves add no jump cap or wait. The four TSLAon Blue keys use public selector challenges and heals at **2 h / 8 h** or **72 h / 24 h** across a **2%** threshold. Read fallback on a reverting leg is immediate. |
| Ondo TSLAon and STRCon shares per token | Ondo routine setter and default admin | Routine upward limits **100 / 200 bps**, respectively, with a **24 h** cooldown. Applying a staged value requires a pinned **30 min** minimum pause. The provider's **24 h** advance notice describes its workflow. |
| Coinbase B20 multiplier and stock feed | Coinbase token operator and registry pauser, Chainlink publishers, and feed proxy owners where verified | Token operator can change the multiplier immediately or schedule it. The pause setter and verified proxy replacement steps have no built-in wait. Feed deviation triggers govern publication. Effective upstream delays remain open. |
| Morpho Aftermarket NVDAc | Fixed adapter and calendar. Chainlink publishes the anchor and market trading drives the pool observation. | Session-specific checks include a **30 min** TWAP window and a **500 bps** haircut ceiling. The separate unresolved NVDAc oracle has unknown bounds and delays. |
| Aave MAG7 Spoke | Role **400** on the source-replacement selector. Aave V3 ACL risk or pool admins set the USDC ceiling. | The debt quote was capped at **USD 1.04**. The oracle and ceiling setters have no internal delay. Published DAO payload delays are **1 / 7 days** by level. Effective caller delays remain open. |
| Kamino Scope and lending reserves | Chainlink and Pyth publishers, mint authorities, Scope admin/resume authority, and KLend market owner | Captured ChainlinkX and direct mint multiplier bands are **80 / 2 bps**. The sampled xStocks and STRCx spot clamps use the adjusted Chainlink anchor as both bounds. Opening Bell multiplies equity and redemption feeds. Kamino publishes **12 h** for the market admin within its stated scope. Deployment-specific admin delays and upstream redemption-rate bounds remain open. |
| Jupiter Lend | Chainlink reports, cache refresh and configuration roles, and authorized vault admins | Published vault code bounds the absolute ratio. Fluid documents **12 h** for program upgrades. Exact deployed cache refresh checks and per-role change delays remain open. |

[EVM roles, source and scope](EVM-TRUST.md) · [Solana roles, source and scope](SOLANA-PRICING.md)

## Verified inventory

The initial kill test cleared the threshold of **five** with **23** keys. The six keys added in the bounded eligibility pass are included below. [Complete keyed replay](../README.md#verify-complete-pricing-coverage), [scope limits](#discovery-bounds-and-remaining-leads)

| Venue | Chain | Markets | Qualifying collateral in this sample |
| --- | --- | ---: | --- |
| Morpho Blue | Ethereum | 5 | Four TSLAon keys and one STRCon key |
| Morpho Blue | Base | 11 | Eight Coinbase stock tokens across isolated USDC markets, including SPCXc |
| Morpho Midnight | Base | 3 | Two METAc maturities and one SPCXc maturity |
| Aave V4 | Base | 1 | Eight Coinbase stock reserves in the MAG7 Spoke, including SPCXc |
| Kamino | Solana | 5 | xStocks, Sentora xStocks, Backpack, Superstate Opening Bell and STRCx |
| Jupiter Lend | Solana | 4 | TSLAx and NVDAx, each in separate USDC and JupUSD borrow vaults |

The commands `python3 scripts/count_markets.py` and `python3 scripts/count_markets.py --inventory` reproduce the initial kill test. Run `python3 scripts/check_coverage.py` for the expanded count and the full supplemental IDs. The `frozen inventory` retains the original evaluated route rows. See the [method](METHOD.md) for pins and inclusion rules.

## Morpho debt size at the inventory pins

| Venue and chain | Loan token | Keys | Below 1 | Below 100 | Whole-token units |
| --- | --- | ---: | ---: | ---: | ---: |
| Blue, Ethereum | USDC | 3 | 2 | 3 | 97.155265 |
| Blue, Ethereum | USDT | 2 | 2 | 2 | 1.842244 |
| Blue, Base | USDC | 11 | 4 | 6 | 14,559.294979 |
| Midnight, Base | USDC | 3 | 0 | 3 | 49.719382 |
| All Morpho keys | Nominal sum | **19** | **8** | **14** | **14,708.011870** |

Run `python3 scripts/check_coverage.py --debt-size` for each full key, raw integer and measurement basis. Blue contributes stored `totalBorrowAssets`, including interest booked through the last accrual. The replay adds no interest from that accrual to the snapshot block. Midnight contributes repayment units from observed positions with a positive stock balance. Such positions can also hold USDC collateral, and the measured amount is their full repayment obligation. Divide both raw USDC and raw USDT amounts by one million. The thresholds are strict and cumulative. The nominal sum combines different tokens and accounting measures without a USD quote. It only contextualizes the market count. [Debt-size method](METHOD.md#debt-size-replay)

At the same Base block, Aave's `getReserveTotalDebt(7)` returned **8,272,284.261566 USDC** for the MAG7 Spoke’s debt reserve. The same pooled value appears on each eligible stock row as activity evidence. The study does not allocate it among the eight stock reserves or include it in the Morpho sum. `Aave RPC snapshot`

## Pooled market IDs

| Venue | Pool or borrower-facing Spoke | Stock routes counted within the pool |
| --- | --- | --- |
| Aave V4 | `0x17905db0e4a3514467539956c084180616ae7b8d` associated with Equities Hub `0xa4d5947eb727a052bae69c593ffc84247ec9864e` | AAPLc, AMZNc, GOOGLc, METAc, MSFTc, NVDAc, SPCXc, TSLAc |
| Kamino xStocks Market | `5wJeMrUYECGq41fxRESKALVcHnNX26TAWy4W98yULsua` | AAPLx, CRCLx, GOOGLx, HOODx, MSTRx, NVDAx, TSLAx |
| Kamino Sentora xStocks Market | `8BNUWRSibVasaAmhYpBCFpGgMisGKfVAf9ho3Cmf6vjr` | NVDAx |
| Kamino Backpack Market | `4iRHKGsTq3e4uut6e4PfyV9AEbNuXaMu9JaSP378p9qy` | MU, SKHY, SNDK |
| Kamino Superstate Opening Bell | `CF32kn7AY8X1bW7ZkGcHc4X9ZWTxqKGCJk6QwrQkDcdw` | FWDI, GLXY |
| Kamino STRCx | `B7a2Dmdnfg8zfZX2814d6Xo6ctxs22jnTuCcjTq5KcPD` | STRCx |

Coinbase supplies token identity and issuance evidence. The loans count under the lending protocols. Kraken's xStocks Vaults deploy collateral into Kamino, so the Kraken, Veda and Sentora labels add no lending market keys.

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
| Edel Finance | Current Canton docs describe stock margin as planned. Edel published a historical account of the separate lending incident. | [Historical reference](#edel-lending-wgooglx). No current eligible pool established. |
| Ostium | Official docs describe perpetual trading. Ostium and Galaxy describe a historical incident in that product. | Outside the lending count. [Historical reference](#ostium-signed-prices). |
| Other adjacent products | Aerodrome trading, Backpack's centralized portfolio margin and OKX's offer to lend stock tokens describe different roles. | No qualifying stock-backed onchain lending pool established from those materials. |

The open items above do not reduce the verified lower bound. See [sources](SOURCES.md) for the endpoints and coverage evidence.

## EVM pricing results, 2026-11-26

The read-only replays cover **16 Morpho Blue markets**, **three Morpho Midnight markets** and the **Aave V4 MAG7 Spoke**. Verified source explains **18 Morpho paths** and all **eight Aave stock reserve paths**. The remaining Morpho market has a pinned quote with an unresolved implementation. A second Base block captures a regular-session quote for the Aftermarket market that returned a typed error at the inventory pin.

- **Same feeds, different loan quote.** Nine Base Blue markets use the same eight stock feed addresses as the Aave Spoke. Midnight uses two of those stock feeds. The sampled Morpho V2 adapters treat one USDC as one USD. Aave independently valued USDC at **USD 0.99987619** at the Base pin, below the debt source's **USD 1.04** cap. For the direct V2 NVDAc market `0xb4b42dd66c…`, the Morpho quote was **151.53047041 USDC per NVDAc**. Dividing Aave’s NVDAc/USD answer by its USDC/USD answer gives a computed **151.54923372 USDC per NVDAc** before risk weighting.
- **Feed selection has a distinct delay.** Both Ethereum oracle selectors use the calculated TSLAon/USD leg as active primary. Each returned **381.825** in its loan token. The Ondo API-labelled backup returned **382.115**. Deviation was **0.0758933828821166%** relative to the backup, below **2%**. Neither selector had an active challenge or heal. The selectors have different challenge/healing periods. Their source also provides immediate read fallback if the selected leg reverts.
- **Multipliers are already in the published stock answer.** Coinbase's registry showed four non-unit multipliers across the eight reserves and eight clear publication-pause flags. The provider describes the Coinbase answers and the calculated Ondo answer as USD per raw whole token inclusive of the issuer's shares-per-token ratio. The lending adapters use that answer once. Ondo's TSLAon `sValue` was **1.0**, unpaused, with no pending value. Both Ethereum adapters take whole-token USD answers and have no ERC-4626 conversion in the price path.
- **None of the sourced lending paths uses an external ERC-4626 collateral wrapper.** The Aave Hub converts internal supply shares to underlying token amounts during position valuation. The Aftermarket route tests the live B20 multiplier as a status guard while consuming a token-level price already adjusted by the feed.

Sources and verification are in the [method](METHOD.md#evm-pricing-and-governance-method), [trust table](EVM-TRUST.md), [pattern diagrams](EVM-PATTERNS.md), and `baseline raw reads` and `supplemental raw reads`. All numeric price rows below come from the offline replays. Short IDs identify the rows for readability. The inventory and replay contain full IDs and addresses.

### Morpho Blue market quotes

| Chain | Market ID prefix | Pair | Path | LLTV | Whole loan tokens per collateral token |
| --- | --- | --- | --- | ---: | ---: |
| Ethereum | `0x0fa9c07baf…` | TSLAon/USDT | V2 selector | 62.5% | 381.825 |
| Ethereum | `0x46f331182a…` | TSLAon/USDC | V2 selector | 62.5% | 381.825 |
| Ethereum | `0xeffa583f87…` | TSLAon/USDC | V2 selector | 62.5% | 381.825 |
| Ethereum | `0xfb91f18d2b…` | TSLAon/USDT | V2 selector | 62.5% | 381.825 |
| Ethereum | `0xd414335506…` | STRCon/USDC | Direct V2 | 62.5% | 105.28525135 |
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

### STRCon and Midnight price paths

STRCon’s calculated Chainlink price is **105.28525135 USD per whole token**, published November 25 at **20:12:35 UTC**. The direct V2 adapter returned `105285251350000000000000000` at Ethereum block **26,501,494**. With 18-decimal STRCon, 6-decimal USDC and an eight-decimal feed, `price = feedAnswer × 1e16`. Dividing `price` by `1e24` gives **105.28525135 USDC per STRCon**. The debt side is fixed at USD 1 per USDC and both vault slots are empty. Ondo’s separate effective `sValue` was **1.073295574329814516 shares per token**, unpaused, with no pending value. The provider describes the calculated answer as already incorporating the shares value. [Replay and controls](METHOD.md#supplemental-pricing-method), [trust table](EVM-TRUST.md)

| Midnight key, Base block 62,656,321 | Maturity (UTC) | Collateral | USDC per base token | B20 WAD multiplier |
| --- | --- | --- | ---: | ---: |
| `0x0309374bf4…` | 2026-12-25 15:00 | METAc | 611.74189967 | `1000313792289598084` |
| `0xc5a22d34eb…` | 2027-03-26 15:00 | METAc | 611.74189967 | `1000313792289598084` |
| `0xd49ed98637…` | 2027-03-26 15:00 | SPCXc | 129.185 | `1000000000000000000` |

For the 8-decimal stock and 6-decimal USDC pairs, the eight-decimal feed answer is multiplied by `1e26` to get raw `price()`, then divided by `1e34` for a whole-token quote. The METAc and SPCXc feed updates were at **00:16:24** and **00:53:50 UTC** on November 26. The feed publishes the token-adjusted answer and both B20 publication-pause flags were clear. There are no vault conversions or independent USD/USDC feeds. Each market also values its separate 6-decimal USDC collateral slot at **1 USDC per USDC**, with a **98%** LLTV. The three stock slots use **62.5%** LLTV. Maturity affects lending terms while the two METAc keys share the exact same stock price path. `Full tuple and raw price reads`, [Midnight diagram](EVM-PATTERNS.md#midnight-with-two-independently-priced-collateral-slots)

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

The original Solana pricing pin covers **11 Kamino routes across three pools** and **four Jupiter vaults**. A [second pricing pin](#opening-bell-and-strcx-pricing) adds three stock routes across two Kamino pools. The original pricing batch was collected at **20:21:21 UTC**, after the inventory batch at slot **474,271,402**. A separate Jupiter API capture has its own timestamps.

- Kamino’s seven xStocks collateral spot routes in the xStocks pool, plus the Sentora pool’s NVDAx route, take a multiplier-adjusted Chainlink Scope anchor as both cap and floor. The Backpack routes combine a Pyth equity share price with a direct mint multiplier. SNDK’s **76.67538 USD/share** input and roughly **8 shares per base token** produced a stored **613.403070 USD/base token** mark. It was about 19 hours old at the pricing anchor.
- Kamino uses independently priced debt reserves. Stored USDC marks were **0.99985012 USD** in xStocks and **0.99986760 USD** in Backpack. Stored PYUSD was **0.99997278 USD** in Sentora. The three debt routes have separate reserve state and caps.
- Jupiter’s TSLAx and NVDAx caches reproduce the public operate and liquidation quote fields at **382.809000000000** and **151.832858905123** debt base tokens per collateral base token, respectively. Each stock’s USDC and JupUSD vaults share the same equity cache. Per-vault accounting exchange prices differ.
- Effective delays for specific deployed oracle configuration roles and the exact newer Jupiter cache refresh checks remain open. The report distinguishes stored reserve marks, reconstructed cache quotes and separately dated API observations.

[Route-by-route prices, caps, controls, diagrams and unknowns](SOLANA-PRICING.md)

## Opening Bell and STRCx pricing

At finalized slot **474,287,774**, Opening Bell priced each stock by multiplying a Pyth equity/USD quote by a Pyth redemption rate of **1 share per token**. Those cached Scope products were **3.415 USD/FWDI** and **12.05 USD/GLXY**. The respective reserve marks were **3.38499** and **21.04502 USD per base token** with older timestamps. STRCx’s Scope clamp took the adjusted Chainlink anchor of **108.609373178363 USD per base token** as both floor and ceiling. The Raydium reference reproduced **108.629174999706 USDC per STRCx** before the clamp.

| Confirmed stock route | Stored debt USD per USDC | Stored debt tokens per collateral base token | Scope spot cross quote, USDC per collateral base token |
| --- | ---: | ---: | ---: |
| Opening Bell / FWDI | 0.99985310 | 3.385487328088 | 3.415512053567 |
| Opening Bell / GLXY | 0.99985310 | 21.048111967648 | 12.051806806876 |
| STRCx / STRCx | 0.99989869 | 108.620377508808 | 108.625658337061 |

The cross quotes use corresponding collateral and debt inputs without risk weighting. Both pools’ USDC Scope marks were **0.99985008 USD/USDC**. Reserve marks and Scope inputs have individual timestamps. [Detailed prices, ages, caps, control roles and diagrams](SOLANA-PRICING.md#opening-bell-and-strcx-at-slot-474287774)

## Supplemental market coverage

The six additional keys are one Morpho Blue market, two Kamino pools and three Morpho Midnight markets. They bring the coverage from the initial **23** to **29** across the same three chains. The eligibility records below and the pinned pricing evidence are both replayable.

| Additional market | Pin | Verified collateral | Debt-side evidence |
| --- | --- | --- | --- |
| Morpho Blue on Ethereum, `0xd4143355064409f31e6ce4f2ca2355df6a9359f620d4db3e8d7131d3b98c3034` | Ethereum 26,501,494 | Ondo STRCon, linked to Strategy's Nasdaq-listed STRC preferred stock, with a 62.5% LLTV | 200,001.001613 USDC supplied and 0.900613 USDC borrowed, with positive debt shares |
| Kamino Superstate Opening Bell, `CF32kn7AY8X1bW7ZkGcHc4X9ZWTxqKGCJk6QwrQkDcdw` | Solana 474,282,785 | FWDI and GLXY, with configured LTVs of 25% and 30% | 550,608.797564 USDC available and 3,522,376.841106 USDC outstanding, truncated to the base unit |
| Kamino STRCx, `B7a2Dmdnfg8zfZX2814d6Xo6ctxs22jnTuCcjTq5KcPD` | Solana 474,283,211 | xStocks STRCx, linked to the same preferred stock, with a configured 50% LTV | 9,872.035188 USDC available and 83,654.665831 USDC outstanding, truncated to the base unit |

Run `python3 scripts/check_coverage.py`. It reuses the original market-key and eligibility logic and reads the supplemental `Morpho`, `Opening Bell` and `STRCx` captures. Kamino's LTVs are base reserve parameters. Borrower permissions and position-specific limits can affect the usable route. Aggregate USDC debt establishes pool lending activity and leaves collateral attribution open.

### Morpho Midnight on Base

The public index returned **84 unmatured Ethereum and Base configurations with positive outstanding credit units** and a null cursor. Four matched the captured issuer collateral addresses. All four were independently read at Base block **62,656,321**. The table uses short market IDs, with full IDs and raw return bytes in the `Midnight capture`.

| Market ID prefix | Stock collateral against USDC | Maturity, UTC date | Native debt units | Repayment obligation, USDC | Indexed lender depth, USDC | Count |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `0x0309374bf4…` | METAc | 2026-12-25 | 30,293,138 | 30.293138 | 364.801160 | Included |
| `0xc5a22d34eb…` | METAc | 2027-03-26 | 15,332,211 | 15.332211 | 364.801162 | Included |
| `0xd49ed98637…` | SPCXc | 2027-03-26 | 4,094,033 | 4.094033 | 364.801162 | Included |
| `0x360146c649…` | NVDAc | 2026-11-27 | Unverified | Unverified | 0 | Excluded under the activity rule |

Each stock slot has a **62.5%** LLTV and a configured price adapter. Each market also has a USDC collateral slot. Positive debt and stock balance were jointly observed in a position for each included key. Each native debt unit represents one USDC base unit of repayment. The public index's lender depth is a separate dated order-book measure and can reflect shared funding. Independent quote fillability remains open. [Pinned adapter prices](#strcon-and-midnight-price-paths)

### Evidence layers for the added markets

- **Issuer statement.** The Base registry supplies the Midnight stock identities. Ondo's registry identifies STRCon. xStocks supplies the STRCx mint. Superstate's asset pages link the FWDI and GLXY mints, and Kamino's announcements describe collateral eligibility. [Source register](SOURCES.md#closing-inventory-coverage)
- **Offering terms.** Superstate and issuer materials describe FWDI and GLXY as tokenized shares through the transfer agent. STRCon is an Ondo security linked to STRC. STRCx is a Backed tracker certificate referencing the same listed preferred share. Coinbase describes the B20 instruments used by Midnight as share-backed certificates. These product descriptions establish the reference instrument and issuance form. [Source register](SOURCES.md#closing-inventory-coverage)
- **Onchain fact.** The original Ethereum pin shows a created STRCon market with a configured oracle, positive LLTV and debt. The two later finalized Solana batches validate the market and reserve accounts, issuer mints, outside-group limits and active USDC debt routes. The Base pin ties each counted Midnight stock configuration to a position with debt and a positive balance in the matching stock slot.
- **Arithmetic.** Divide USDC base units by one million. The Kamino debt field stores a fixed-point value. Shift right by 60 bits before converting the floored base units to USDC. The Opening Bell reserves share one market key. The Midnight maturities define distinct keys and cached depth is assessed per key without summing across books.
- **Interpretation.** Direct issuer equity appears in the lending sample alongside tracker certificates and other third-party instruments. The combined count is a lower bound assembled across dated pins. It measures eligibility under the study rules, with no inference about borrower access, market share, custody quality or uptime.

### Discovery bounds and remaining leads

| Lead | Closing evidence and remaining requirement |
| --- | --- |
| Morpho on Ethereum and Base | Exact-address search covered **2,932** addresses and returned **54** canonical indexed keys. Five were new relative to the original exact-address response. Of those, one passed the stock-market rule and pinned reads. Three referenced the FLHY bond ETF and one used USDY, a Treasury-linked note. The search used the dated Ondo Ethereum registry, the original Base Coinbase registry, a bounded xStocks registry traversal covering published direct addresses and wrapper addresses in those pages plus original samples, and the Ethereum SBET address. The final xStocks page requested still advertised a next page. Additional addresses, unsupported wrapper families, other chains and omissions in the index remain open. The separate Midnight query omitted markets without outstanding credit units, and covered only the same captured issuers and chains. |
| Direct issuer and security-entitlement tokens | Superstate's FWDI and GLXY match active reserves in the same Opening Bell pool. The captured reserve list contains no EXOD reserve there. The exact Ethereum SBET search returned no match in the Morpho index. Securitize describes distinct issuer-sponsored shares and convertible security entitlements. Its issuance materials do not identify a qualifying pinned loan route for SECZ or the entitlement products checked here. Securitize venues and other direct issuer deployments remain unsurveyed at the address level. |
| Teller | The aggregate public table dated Nov 26 lists Coinbase AAPLc on Base and reports Ondo and xStocks collateral on Ethereum. Individual TSLAon and TSLAx pages identify the token addresses, and the stock page gives historical eligibility and terms. The aggregate LTV and APR can come from different pools. Teller describes price-based borrowing at origination and fixed-term loans with no price-triggered liquidation during the term. A keyless pool result did not surface in the inspected pages. Pool factory deployment events and pinned pool terms, balances and debt require a generation-aware reader. The partner pool API requires authentication. |
| TermMax | The public market page identifies an individual TSLAon/USDT BNB Chain deployment with a February 27, 2026 maturity. That dated market is historical. Other Ondo and bStocks maturities and funded open orders still need per-market verification. |
| Remaining routes | The original Euler result still applies to its deprecated vault pair. Kamino's website lists Backpack SPCX, with the original account capture still requiring an elevation-group check for that route. Loopscale's empty sampled quotes are request-specific. Spout's launch state and permissioned routes for the other leads still require stable market IDs and evidence of usable debt capacity. |

[Closing sources](SOURCES.md#closing-inventory-coverage)

## Historical reference cases

### Edel Lending wGOOGLx

**July 1, 2026.** Edel reported that its lending deployment used an inflated conversion rate between wrapped Alphabet xStock, wGOOGLx, and its underlying GOOGLx. CoinDesk reported that the resulting inflated collateral value supported borrowing and attributed to Edel the account that Chainlink was reporting the correct underlying Alphabet share price of about **USD 357**. The date and affected pricing layer are supported by Edel's same-day statement. The assessment of the underlying quote rests on attributed reporting, with no independent incident-period series here. [Historical sources](SOURCES.md#historical-incident-references)

- **Issuer statement.** Backed identifies GOOGLx as the Alphabet Class A tracker and documents the wrapped xStocks share-to-token conversion. Edel is the primary source for its own lending incident.
- **Offering terms.** Backed describes GOOGLx as a tracker certificate. The wrapper represents deposited tokens and adds a conversion input to lending valuation.
- **Onchain fact.** The review uses public accounts of the historical lending deployment. It has no independently pinned incident-period price or wrapper-rate series.
- **Arithmetic.** In unit terms, `USD per underlying token × underlying tokens per wrapper share = USD per wrapper share`. An overstated conversion input raises the computed wrapper value even if the underlying quote is held fixed. The equation illustrates the dependency and supplies no historical magnitude.
- **Interpretation.** A lender using wrapper shares trusts the wrapper conversion along with the underlying quote. The historical case is distinct from Edel's current Canton perpetuals product and its planned stock-margin layer.

### Ostium signed prices

**July 15, 2026.** Ostium's July 29 postmortem says its offchain pricing and signing infrastructure was compromised and unauthorized BTC/USD reports were accepted for trade settlement. Galaxy's July 17 analysis also attributes the incident to compromised signing and forwarding authority. Confidence is high for the date, the affected trust layer and the asset class. The protocol's forensic account is the basis for the reported withdrawal amount, and this review does not independently adjudicate the initial compromise or subsequent recovery. [Historical sources](SOURCES.md#historical-incident-references)

- **Issuer statement.** Ostium, the venue operator, published the incident and recovery updates. BTC/USD was the affected reference market.
- **Offering terms.** Ostium describes perpetual-like instruments using USDC margin and a liquidity-provider vault. The incident involved derivatives settlement. It contributes no market key to the stock-backed lending inventory.
- **Onchain fact.** Ostium reports that **23,752,746 USDC** was withdrawn from the public liquidity-provider vault. That is a reported gross withdrawal, with no independent transaction reconciliation in this review.
- **Arithmetic.** The reported quantity divided by one million rounds to **23.75 million USDC** to two decimals, consistent with Galaxy's approximate magnitude. Any final net-loss number would need a separate recovery ledger.
- **Interpretation.** A verifier can recognize a report's authorized signer while the reported price is wrong. The historical case illustrates why price publication and governance over feed replacement are distinct trust assumptions.
