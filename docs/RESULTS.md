# Results, 2026-11-26

On 26 November 2026, **25 of 45 stock-collateral routes** passed through ordinary moves in the selected feed’s valid stock price without a verified lender-side jump cap. Another **15** had a lending-side rule for the stock price. **Four** bounded only the absolute stock-to-debt price ratio. **One** route’s internals remain unresolved. The survey found no verified lending-layer waiting period for ordinary stock-price updates. Delays for changing sources, issuer multipliers and other settings apply separately. Effective delays remain unknown where the evidence ends at a published role or contract interface. [Route classes](#where-the-rules-apply)

The 45 routes span **29 market keys**. **15 of 29** reached 100 units in the measured debt asset, including six keys measured with pooled debt. Eight of 19 Morpho keys were below one loan-token unit. [Debt size by venue](#debt-size-by-venue) · [Debt by loan asset and stock-price control](#debt-by-loan-asset-and-stock-price-control)

## Prior art and what this adds

- Aave's September B20 assessments cover the initial Base equity listings, oracle design, issuance procedures and collateral parameters for a single venue. [Aave B20 assessments](https://governance.aave.com/t/coinbase-b20-equities-on-base-assessments/25690)
- Chainlink documents token-level pricing and corporate actions for Coinbase and Ondo. Steakhouse documents its delayed feed selector. Kamino's Scope code documents composite, clamp and provider inputs. [Chainlink Coinbase](https://docs.chain.link/data-feeds/tokenized-equity-feeds/coinbase) · [Chainlink Ondo](https://docs.chain.link/data-feeds/tokenized-equity-feeds/ondo) · [Steakhouse MetaOracle](https://www.steakhouse.financial/docs/products/infrastructure/metaoracle) · [Kamino Scope](https://github.com/Kamino-Finance/scope/tree/a09283d8dd94a96947e4eaef2903b3fad4c3bc26/programs/scope/src/oracles)
- Galaxy reports on Ostium's derivatives incident. RWA.xyz tracks tokenized stock assets and market metrics. This study joins a dated lending inventory to valuation paths, control classes and debt measures across three chains, and publishes an analytical replay with selected independent chain checks. [Galaxy, July 17](https://www.galaxy.com/insights/research/ostium-left-an-opening-for-exploiters-and-24m-went-out-the-door) · [RWA.xyz](https://app.rwa.xyz/)

## Where the rules apply

| Route cohort | Routes | Stock mark or pair-ratio control | Other control counted |
| --- | ---: | --- | --- |
| Base Blue direct V2 | 9 | Published stock answer passes through | B20 corporate-action workflow upstream |
| Base Midnight V2 | 3 | Published stock answer passes through | B20 corporate-action workflow upstream |
| Ethereum Blue TSLAon selectors | 4 | Selected feed's answer passes through | Stored feed selection has challenge/heal delays. The calculated leg uses Ondo issuer multiplier limits. |
| Ethereum Blue STRCon direct V2 | 1 | Published stock answer passes through | Ondo issuer multiplier limits |
| Base Aftermarket NVDAc | 1 | Session-specific mark acceptance checks and a bounded haircut component | B20 corporate-action workflow upstream |
| Base unresolved NVDAc | 1 | Unknown | Unknown |
| Aave MAG7 | 8 | Published stock answer passes through | USDC debt mark has a USD 1.04 ceiling. |
| Kamino xStocks and Sentora xStocks | 8 | Scope forces the composite to the adjusted Chainlink anchor | Scope multiplier approvals and Scope debt-price band |
| Kamino Backpack | 3 | Reserve validation covers age, spot/TWAP and price heuristics | Scope mint multiplier approvals and Scope debt-price band |
| Kamino Opening Bell | 2 | Reserve validation covers age, spot/TWAP and price heuristics | Scope debt-price band |
| Kamino STRCx | 1 | Scope forces the composite to the adjusted Chainlink anchor | Scope multiplier approvals and Scope debt-price band |
| Jupiter Lend | 4 | Vault source checks absolute stock-to-debt ratio and bounds the accounting ratio used in ticks | Same cache per stock across debt assets |

The 15 stock-price rules cover 14 Kamino routes and one Aftermarket route. Aftermarket applies session-specific acceptance criteria. Nine Kamino routes tie their stock price to a Chainlink-based reference that moves with the market. All 14 apply reserve validation. Their **200–500 bps** spot/TWAP checks compare spot prices with time-weighted averages. Absolute bands screen the dollar price itself and can be broad, as with GLXY’s **USD 10–30** band. These rules govern which prices the route accepts. A cap on the change between successive accepted prices remains unverified. The four Jupiter routes have published absolute ratio bounds. [Kamino reserve settings](SOLANA-PRICING.md#reserve-marks-usdc-inputs-and-change-controls)

Among the 25 routes that pass through ordinary stock-feed updates, four Morpho routes use delayed stored feed selection and eight Aave routes cap the USDC debt quote. Those controls apply to stored feed selection and debt valuation respectively. Basic source validity still applies. For example, Aave requires the stock feed’s answer to be positive. The **22 debt-quote bounds** include those eight Aave routes and 14 Kamino routes with a configured **USD 0.97–1.00** Scope debt band. **Five** routes have an Ondo routine issuer multiplier limit on at least one leg, and **12** have Scope multiplier approval bands. Categories can overlap. Jupiter’s ratio checks are supported by published vault source. Executed program binaries were outside the source check. [Method](METHOD.md#route-control-classification) · [EVM change authority](EVM-TRUST.md#institutional-authority-and-effective-delays) · [Solana roles and controls](SOLANA-PRICING.md#change-controls-and-trust) · [Pinned Aave oracle source](https://github.com/aave/aave-v4/blob/c1856d565a7b63b7c7e75a2797064eb981af15f4/src/spoke/AaveOracle.sol)

## Who can change the price?

| Observed path | Who controls the input | Observed bound and delay |
| --- | --- | --- |
| Morpho Blue and Midnight V2 | Market creator fixes oracle wiring. Upstream publishers set the feed answer. | The sampled V2 adapters themselves add no jump cap or wait. The four TSLAon Blue keys use public selector challenges and heals at **2 h / 8 h** or **72 h / 24 h** across a **2%** threshold. Read fallback on a reverting leg is immediate. |
| Ondo TSLAon and STRCon shares per token | Ondo routine setter and default admin | Routine upward limits **100 / 200 bps**, respectively, with a **24 h** cooldown. Applying a staged value requires a pinned **30 min** minimum pause. The provider's **24 h** advance notice describes its workflow. |
| Coinbase B20 multiplier and stock feed | Coinbase token operator and registry pauser, Chainlink publishers, and feed proxy owners where verified | The operator can schedule updates. Base labels the immediate setter deprecated and reserves it for emergency overrides. The pause setter and verified proxy replacement steps have no built-in wait. Feed deviation triggers govern publication. Effective upstream delays remain open. |
| Morpho Aftermarket NVDAc | Fixed adapter and calendar. Chainlink publishes the anchor and market trading drives the pool observation. | Session-specific checks include a **30 min** TWAP window and a **500 bps** haircut ceiling. The separate unresolved NVDAc oracle has unknown bounds and delays. |
| Aave MAG7 Spoke | Role **400** on the source-replacement selector. Aave V3 ACL risk or pool admins set the USDC ceiling. | The debt quote was capped at **USD 1.04**. The oracle and ceiling setters have no internal delay. The AccessManager’s admin delay on the configurator and the grant delay for role 400 were both **0 s**, and the configurator was not closed ([reads](#accessmanager-delays-at-the-pin)). The Base DAO Level 1 payload queue delay was **24 h** at the pin. Per-account execution delays remain open. |
| Kamino Scope and lending reserves | Chainlink and Pyth publishers, mint authorities, Scope admin/resume authority, and KLend market owner | Captured ChainlinkX and direct mint multiplier bands are **80 / 2 bps**. The sampled xStocks and STRCx spot clamps use the adjusted Chainlink anchor as both bounds. Opening Bell multiplies equity and redemption feeds. Kamino publishes **12 h** for the market admin within its stated scope. Deployment-specific admin delays and upstream redemption-rate bounds remain open. |
| Jupiter Lend | Chainlink reports, cache refresh and configuration roles, and authorized vault admins | Published vault code bounds the absolute ratio. Fluid documents **12 h** for program upgrades. Exact deployed cache refresh checks and per-role change delays remain open. |

The Base controller’s pinned **24 h** Level 1 setting is the delay assigned when a payload is created. The controller permits execution only after the queue timestamp plus the payload’s stored delay. Voting and delivery add time before queuing. The table also records enforced contract checks and published institutional procedures. Effective delays for direct callers would require role-holder mapping, which the brief excludes. Compliance with offchain approval procedures and their real-world enforcement remain unverified. [Aave payload controller](https://github.com/aave-dao/aave-governance-v3/blob/main/src/contracts/payloads/PayloadsControllerCore.sol) · [EVM roles, source and scope](EVM-TRUST.md#institutional-authority-and-effective-delays) · [Solana roles, source and scope](SOLANA-PRICING.md)

## Verified inventory

The initial kill test cleared the threshold of **five** with **23** keys. The six keys added in the bounded eligibility pass are included below. [Complete keyed replay](../README.md#run-it), [scope limits](#discovery-bounds-and-remaining-leads)

| Venue | Chain | Markets | Qualifying collateral in this sample |
| --- | --- | ---: | --- |
| Morpho Blue | Ethereum | 5 | Four TSLAon keys and one STRCon key |
| Morpho Blue | Base | 11 | Eight Coinbase stock tokens across isolated USDC markets, including SPCXc |
| Morpho Midnight | Base | 3 | Two METAc maturities and one SPCXc maturity |
| Aave V4 | Base | 1 | Eight Coinbase stock reserves in the MAG7 Spoke, including SPCXc |
| Kamino | Solana | 5 | xStocks, Sentora xStocks, Backpack, Superstate Opening Bell and STRCx |
| Jupiter Lend | Solana | 4 | TSLAx and NVDAx, each in separate USDC and JupUSD borrow vaults |

The commands `python3 scripts/count_markets.py` and `python3 scripts/count_markets.py --inventory` reproduce the initial kill test. Run `python3 scripts/check_coverage.py` for the expanded count and the full supplemental IDs. The `frozen inventory` retains the original evaluated route rows. See the [method](METHOD.md) for pins and inclusion rules.

## Debt size by venue

| Venue and chain | Keys | Below 1 | At least 100 | Measure |
| --- | ---: | ---: | ---: | --- |
| Morpho Blue, Ethereum | 5 | 4 | 0 | 97.155265 USDC across three keys and 1.842244 USDT across two |
| Morpho Blue, Base | 11 | 4 | 5 | 14,559.294979 USDC across 11 keys |
| Morpho Midnight, Base | 3 | 0 | 0 | 49.719382 USDC in repayment units across three maturities |
| Aave V4, Base | 1 | 0 | 1 | 8,272,284.261566 USDC pooled Spoke debt |
| Kamino, Solana | 5 | 0 | 5 | Active pooled stablecoin reserve debt by pool |
| Jupiter Lend, Solana | 4 | 0 | 4 | Vault API debt by stock/debt pair |
| **Total keys** | **29** | **8** | **15** | Count uses each key's measured debt asset. |

### Per-key amounts

The full-key report `python3 scripts/check_coverage.py --debt-size` supplies the raw integer, decimals, basis and pin per key. For the 16 isolated Blue markets, amounts below one unit are shown as a band. The four Jupiter API figures are rounded to the nearest hundred loan tokens. The table uses the eligible stablecoin reserve only for each pooled key.

| Venue / key prefix or label | Stock or pool | Measured debt in loan-token units | Basis / anchor |
| --- | --- | ---: | --- |
| Blue Ethereum `0x0fa9c07baf…` | TSLAon | <1 USDT | Stored borrow assets, block 26,501,494 |
| Blue Ethereum `0x46f331182a…` | TSLAon | <1 USDC | Stored borrow assets, block 26,501,494 |
| Blue Ethereum `0xd414335506…` | STRCon | <1 USDC | Stored borrow assets, block 26,501,494 |
| Blue Ethereum `0xeffa583f87…` | TSLAon | 95.344652 USDC | Stored borrow assets, block 26,501,494 |
| Blue Ethereum `0xfb91f18d2b…` | TSLAon | <1 USDT | Stored borrow assets, block 26,501,494 |
| Blue Base `0x0cc78b1f49…` | GOOGLc | <1 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0x44b343b508…` | METAc | 363.288403 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0x4f9329a87a…` | MSFTc | 25.124657 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0x91360eea26…` | NVDAc | <1 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0xa3913d896b…` | GOOGLc | 4,868.018891 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0xae1a304862…` | AAPLc | 3,110.586868 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0xb4b42dd66c…` | NVDAc | 500.369547 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0xc819df1685…` | TSLAc | <1 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0xcca091ada0…` | AMZNc | 25.145280 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0xce983b9ee6…` | SPCXc | 5,666.598689 USDC | Stored borrow assets, block 62,656,321 |
| Blue Base `0xfef5641f70…` | NVDAc | <1 USDC | Stored borrow assets, block 62,656,321 |
| Midnight `0x0309374bf4…` | METAc | 30.293138 USDC | Repayment units, block 62,656,321 |
| Midnight `0xc5a22d34eb…` | METAc | 15.332211 USDC | Repayment units, block 62,656,321 |
| Midnight `0xd49ed98637…` | SPCXc | 4.094033 USDC | Repayment units, block 62,656,321 |
| Aave MAG7 | Pooled Spoke | 8,272,284.261566 USDC | Pooled Spoke reserve, block 62,656,321 |
| Kamino xStocks | Pooled reserve | 5,990,478.181673 USDC | Stored reserve debt, slot 474,271,402 |
| Kamino Sentora xStocks | Pooled reserve | 3,358,631.589901 PYUSD | Stored reserve debt, slot 474,271,402 |
| Kamino Backpack | Pooled reserve | 217,889.553455 USDC | Stored reserve debt, slot 474,271,402 |
| Kamino Opening Bell | Pooled reserve | 3,522,376.841106 USDC | Stored reserve debt, slot 474,282,785 |
| Kamino STRCx | Pooled reserve | 83,654.665831 USDC | Stored reserve debt, slot 474,283,211 |
| Jupiter vault 77 | TSLAx / USDC | ≈266,100 USDC | Vault API, 19:50:08 UTC |
| Jupiter vault 80 | NVDAx / USDC | ≈303,700 USDC | Vault API, 19:50:08 UTC |
| Jupiter vault 81 | TSLAx / JupUSD | ≈153,600 JupUSD | Vault API, 19:50:08 UTC |
| Jupiter vault 84 | NVDAx / JupUSD | ≈26,200 JupUSD | Vault API, 19:50:08 UTC |

Blue records borrow assets through the last accrual. Midnight records the full repayment obligation for observed positions with stock collateral, including positions that also hold USDC collateral. Aave and Kamino record pooled debt. The MAG7 collateral attribution below applies to the pool in aggregate. Kamino’s pool totals leave the mix of collateral open. Both leave each stock’s share of debt open. Jupiter's four vault amounts are collateral-specific at the separately dated API observation. The 100-unit floor applies within each asset. There is no cross-venue sum or conversion to USD. [Debt-size method](METHOD.md#debt-size-replay) · [Evidence provenance](../evidence/README.md)

### Why MAG7 collateral attribution is stock-only

At Base block **62,656,321**, the MAG7 Spoke returned **nine reserves**. Eight matched the verified stock token addresses. The sole non-stock reserve was **USDC (ID 7)**. Its latest dynamic configuration key was **0**, and the collateral factor at key 0 was **0 bps**.

The pinned Spoke source defines key 0 as the first key and increments the key when a configuration is added. Position accounting reads the user’s stored key or the latest key on refresh, and includes a reserve in collateral valuation only when its factor is positive. USDC therefore had no older key with a positive factor at this block. The **8,272,284.261566 USDC** is pooled debt in a Spoke where only stock reserves could contribute collateral value to the health factor. The reserve debt getter gives no per-borrower or per-stock allocation and establishes neither the collateral mix at origination nor current recoverability. [State checks and source](SOURCES.md#round-2-mag7-collateral-attribution)

## Debt by loan asset and stock-price control

Each cell counts canonical market keys with at least 100 measured units of the named loan asset. Read the class on the stock routes associated with that asset. The 14 keys below the floor account for the rest of the 29. No qualifying key had mixed qualifying loan assets, mixed stock-price classes or an unresolved class. [Venue reconciliation](#debt-size-by-venue) · [Route classes](#where-the-rules-apply)

| Loan asset | Pass-through | Stock-price rule | Pair-ratio only | Unresolved | Total keys | Of which pooled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| USDC | 6 | 4 | 2 | 0 | 12 | 5 |
| PYUSD | 0 | 1 | 0 | 0 | 1 | 1 |
| JupUSD | 0 | 0 | 2 | 0 | 2 | 0 |
| **Total** | **6** | **5** | **4** | **0** | **15** | **6** |

The six USDC pass-through keys are five Base Morpho Blue markets and the MAG7 Spoke. The five stock-price-rule keys are the Kamino pools. Four Jupiter vaults account for the pair-ratio-only column. The six pooled observations count MAG7 and each Kamino pool once, regardless of how many stock routes the pool offers. MAG7’s stock-only collateral eligibility applies at the pin. Kamino pool debt can include borrowing against other collateral. Pool totals leave the amount backed by each stock open. The table adds market counts only. Balances stay in their own loan units. [MAG7 state](#why-mag7-collateral-attribution-is-stock-only) · [Measurement and join method](METHOD.md#debt-size-replay) · [Published aggregates](../evidence/2026-11-26/analysis.json)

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

- **Same feeds, different loan quote.** Nine Base Blue markets use the same eight stock feed addresses as the Aave Spoke. Midnight uses two of those stock feeds. The sampled Morpho V2 adapters treat one USDC as one USD. Aave independently valued USDC at **USD 0.99987619** at the Base pin, below the debt source's **USD 1.04** cap. For the direct V2 NVDAc market `0xb4b42dd66c…`, the Morpho quote was **151.53047041 USDC per NVDAc**. Dividing Aave’s NVDAc/USD answer by its USDC/USD answer gives a computed **151.54923372 USDC per NVDAc** before risk weighting. The study-computed Aave ratio was **0.01876331 USDC per NVDAc higher** (about **1.24 bps**).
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

All nine reserves were at dynamic key 0 at the pin, so no position could carry an earlier key. The stock price column is the USD answer per raw whole token. Multipliers are shown as raw WAD integers so the exact reported state reproduces. [Pinned reserve enumeration](SOURCES.md#round-2-mag7-collateral-attribution)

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

The Aave price-source replacement selector mapped to role **400** on the pinned configurator. [Three AccessManager delay views](#accessmanager-delays-at-the-pin) follow. The [trust table](EVM-TRUST.md) gives the published scope of that role and the separate DAO execution framework. Feed observation timestamps and issuer registry values are available at the same block, but no signed offchain stock print or multiplier-at-report calculation was reconstructed. The feed label and source code establish the observed input interface. Quote arithmetic does not establish offchain market freshness, custody, or redemption availability.

### AccessManager delays at the pin

At Base block **62,656,321**, the MAG7 Spoke and its SpokeConfigurator (`0x0191b1aa…`) both returned the same AccessManager (`0x4010c946…1cc6`) from `authority()`. Five views on that AccessManager do not depend on who holds a role:

| View | Result | Meaning |
| --- | ---: | --- |
| `getTargetFunctionRole(configurator, 0x7f1e3675)` | **400** | The price-source update `updateReservePriceSource(address,uint256,address)` is restricted to role 400. |
| `getRoleAdmin(400)` | **0** | Role 400 is granted by holders of role 0, the AccessManager’s ADMIN_ROLE. |
| `getTargetAdminDelay(configurator)` | **0 s** | Changing which roles may call the configurator has no AccessManager wait. |
| `isTargetClosed(configurator)` | **false** (0) | The configurator accepts role-authorized calls. |
| `getRoleGrantDelay(400)` | **0 s** | Granting role 400 has no AccessManager wait. |

Together with the [Level 1 DAO queue of 86,400 s](EVM-TRUST.md#institutional-authority-and-effective-delays), these are the account-independent waits found. The AccessManager adds no target-admin or role-grant wait on this path. Any per-account execution delay for a role 400 holder is unread: it is set per account when the role is granted, and reading it needs the role-holder mapping this study excludes. A direct role 400 call therefore still has an unverified wait. [Fetch manifest](../evidence/2026-11-26/public-fetch.json) · [Selector signatures](SOURCES.md#round-2-mag7-collateral-attribution)

## Solana pricing and governance at slot 474,280,106

The original Solana pricing pin covers **11 Kamino routes across three pools** and **four Jupiter vaults**. A [second pricing pin](#opening-bell-and-strcx-pricing) adds three stock routes across two Kamino pools. The original pricing batch was collected at **20:21:21 UTC**, after the inventory batch at slot **474,271,402**. A separate Jupiter API capture has its own timestamps.

- Kamino’s seven xStocks collateral spot routes in the xStocks pool, plus the Sentora pool’s NVDAx route, take a multiplier-adjusted Chainlink Scope anchor as both cap and floor. The sampled xStocks reserves value raw token units using that adjusted mark and apply no second mint multiplier. The Backpack routes combine a Pyth equity share price with a direct mint multiplier. SNDK’s **76.67538 USD/share** input and roughly **8 shares per base token** produced a stored **613.403070 USD/base token** mark. It was about 19 hours old at the pricing anchor. [Scope path and reserve accounting](SOLANA-PRICING.md#kamino-xstocks-and-sentora-xstocks)
- Kamino uses independently priced debt reserves. Stored USDC marks were **0.99985012 USD** in xStocks and **0.99986760 USD** in Backpack. Stored PYUSD was **0.99997278 USD** in Sentora. The three debt routes have separate reserve state and caps.
- Jupiter’s TSLAx and NVDAx caches reproduce the public operate and liquidation quote fields at **382.809000000000** and **151.832858905123** debt base tokens per collateral base token, respectively. Each stock’s USDC and JupUSD vaults share the same equity cache. Per-vault accounting exchange prices differ.
- Effective delays for specific deployed oracle configuration roles and the exact newer Jupiter cache refresh checks remain open. The report distinguishes stored reserve marks, reconstructed cache quotes and separately dated API observations.

[Route-by-route prices, caps, controls, diagrams and unknowns](SOLANA-PRICING.md)

## Opening Bell and STRCx pricing

At finalized slot **474,287,774**, Opening Bell priced each stock by multiplying a Pyth equity/USD quote by a Pyth redemption rate of **1 share per token**. Those cached Scope products were **3.415 USD/FWDI** and **12.05 USD/GLXY**. The respective reserve marks were **3.38499** and **21.04502 USD per base token** with ages of **172,129 s** and **4,267,030 s** respectively. The GLXY reserve mark was about **49.4 days** old and carried the stale flag. STRCx’s Scope clamp took the adjusted Chainlink anchor of **108.609373178363 USD per base token** as both floor and ceiling. The Raydium reference reproduced **108.629174999706 USDC per STRCx** before the clamp.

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

**July 1, 2026 UTC.** At **03:04:58 UTC**, Edel attributed the inflated collateral valuation to “manipulation of the wrapped xStocks exchange rate between wGOOGLx and GOOGLx.” Edel reported about **78×**, which CoinDesk describes as about 78 times what the wrapped collateral should have been worth. The statement placed the event earlier that day, so the U.S.-local date may be June 30. CoinDesk reported that the resulting inflated collateral value supported borrowing and attributed to Edel the account that Chainlink was reporting the correct underlying Alphabet share price of about **USD 357**. The date and affected pricing layer are supported by Edel's same-day statement. The assessment of the underlying quote rests on attributed reporting, with no independent incident-period series here. [Historical sources](SOURCES.md#historical-incident-references)

- **Issuer statement.** Backed identifies GOOGLx as the Alphabet Class A tracker and documents the wrapped xStocks share-to-token conversion. Edel is the primary source for its own lending incident.
- **Offering terms.** Backed describes GOOGLx as a tracker certificate. The wrapper represents deposited tokens and adds a conversion input to lending valuation.
- **Onchain fact.** The review uses public accounts of the historical lending deployment. It has no independently pinned incident-period price or wrapper-rate series.
- **Arithmetic.** In unit terms, `USD per underlying token × underlying tokens per wrapper share = USD per wrapper share`. An overstated conversion input raises the computed wrapper value even if the underlying quote is held fixed. The equation illustrates the dependency. The ~78× figure comes from Edel’s statement.
- **Interpretation.** A lender using wrapper shares trusts the wrapper conversion along with the underlying quote. The historical case is distinct from Edel's current Canton perpetuals product and its planned stock-margin layer.

### Ostium signed prices

**July 15, 2026.** Ostium's July 29 postmortem says its offchain pricing and signing infrastructure was compromised and unauthorized BTC/USD reports were accepted for trade settlement. Galaxy's July 17 analysis also attributes the incident to compromised signing and forwarding authority. Confidence is high for the date, the affected trust layer and the asset class. The protocol's forensic account is the basis for the reported withdrawal amount, and this review does not independently adjudicate the initial compromise or subsequent recovery. [Historical sources](SOURCES.md#historical-incident-references)

- **Issuer statement.** Ostium, the venue operator, published the incident and recovery updates. BTC/USD was the affected reference market.
- **Offering terms.** Ostium describes perpetual-like instruments using USDC margin and a liquidity-provider vault. The incident involved derivatives settlement. It contributes no market key to the stock-backed lending inventory.
- **Operator-reported onchain activity.** Ostium reports that **23,752,746 USDC** was withdrawn from the public liquidity-provider vault. That is a reported gross withdrawal, with no independent transaction reconciliation in this review.
- **Arithmetic.** The reported quantity divided by one million rounds to **23.75 million USDC** to two decimals, consistent with Galaxy's approximate magnitude. Any final net-loss number would need a separate recovery ledger.
- **Interpretation.** A verifier can recognize a report's authorized signer while the reported price is wrong. The historical case illustrates why price publication and governance over feed replacement are distinct trust assumptions.
