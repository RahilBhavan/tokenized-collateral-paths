# Solana collateral pricing

Kamino reads separate USD inputs for stock collateral and debt. The xStocks routes take their effective price from a multiplier-adjusted Chainlink anchor in Scope. The Backpack routes multiply a Pyth share price by the mint’s scaled-UI multiplier in Scope. Jupiter’s four vaults use two Chainlink caches, one per stock. The USDC and JupUSD variants of each stock returned the same pre-accounting quote.

## Evidence anchors

| Evidence | Anchor | What it establishes |
| --- | --- | --- |
| `Inventory accounts` | Finalized slot **474,271,402**, 2026-11-26 19:50:17 UTC | The three Kamino pools, four Jupiter vaults and 15 verified routes sampled here. |
| `Pricing accounts` | Finalized slot **474,280,106**, 2026-11-26 20:21:21 UTC | One batch of 45 accounts covering reserves, mint state, Scope prices and mappings, Jupiter config, oracle cache, vault accounting state and Clock. Individual prices carry their own update times and some refer to much older observations. |
| `Jupiter API` | Retrieved 2026-11-26 20:21:22 UTC. Oracle fields report about 20:21:17 UTC. | Separately dated operate and liquidation quotes, caps, and API token USD references. The endpoint supplies no Solana slot. |

## Kamino xStocks and Sentora xStocks

```mermaid
flowchart LR
    CL["Chainlink v10 equity USD/share"] --> Adj["× report multiplier, shares per base token"]
    Adj --> X["Scope ChainlinkX, USD per base token"]
    X --> MR["Scope MostRecentOf"]
    PY["Pyth Lazer stock-token USD entry"] --> MR
    MR --> Clamp["Scope clamp, both bounds use ChainlinkX"]
    X --> Clamp
    X --> EMA["Scope 1h TWAP entry"]
    EMA --> R["KLend reserve checks and stores USD mark"]
    Clamp --> R
    C["Deposited cToken native units"] --> ER["× underlying assets per cToken"]
    ER --> V["Collateral value and LTV"]
    R --> V
```

At the pin each of the seven stock spot indices uses a `MostRecentOf` input with a **500 bps** cross-source spread setting and **600 s** source-age setting. The consuming `CappedFloored` entry also has a **600 s** input-age setting. Its cap and floor point to the same ChainlinkX entry in every case. The published code clamps with `max(floor, min(cap, candidate))`, so the output value equals that anchor when the inputs pass the configured checks. Each Scope 1-hour TWAP entry points to the ChainlinkX entry. Six of the seven ChainlinkX entries also reference a Pyth Lazer equity entry at 500 bps. CRCLx has no such direct reference; it still has a Pyth leg in the composite.

The published ChainlinkX path multiplies the report’s equity price by its current multiplier. The mint’s Token-2022 multiplier changes displayed balances. KLend’s xStocks reserves read the already adjusted Scope output, so the asset-side calculation uses raw token quantities and applies no second mint multiplier. Each reserve’s underlying mint is the issuer-listed Solana stock mint. The xStocks use 8 mint decimals. The separate KLend cToken accounting rate converts deposited receipt units to underlying native units before valuing collateral. [Source register](SOURCES.md#solana-pricing-and-change-controls)

## Kamino Backpack

```mermaid
flowchart LR
    PY["Pyth Lazer, USD per equity share"] --> SC["Scope MultiplicationChain"]
    M["Token-2022 mint, displayed shares per base token"] --> O["Scope Token2022Multiplier"]
    O --> SC
    SC --> V["KLend reserve, USD per base token"]
    SC --> T["Scope 1h TWAP"] --> V
    C["Deposited cToken native units × assets per cToken"] --> Value["Collateral value and LTV"]
    V --> Value
```

MU, SKHY and SNDK use the issuer-listed 6-decimal Token-2022 mints. Scope spot entries 161, 162 and 164 multiply Pyth Lazer feed IDs 1298, 3437 and 2858 by Scope mint-multiplier entries 178, 179 and 181, respectively. The product uses the older input timestamp and its configured input-age limit is **600 s**. The effective mint multipliers at the pin were **1.0001831458654449**, **1**, and **8.000000402313892**. SNDK’s Pyth entry was **76.67538 USD per share**. The captured Scope product and KLend reserve mark both round to **613.403070 USD per base token**. The reserve’s published spot and TWAP ages greatly exceeded its reserve limits at capture. [Source register](SOURCES.md#solana-pricing-and-change-controls)

## Kamino debt input

```mermaid
flowchart LR
    CL["Chainlink USD stablecoin feed"] --> MR["Scope MostRecentOf"]
    PY["Pyth Lazer USD stablecoin feed"] --> MR
    MR --> Bound["Scope clamp at $0.97–$1.00"]
    PY --> EMA["Pyth Lazer EMA"]
    Bound --> DR["KLend stored USD per debt token"]
    EMA --> DR
    DR --> D["Debt native units / 1e6 × mark × borrow factor"]
    C["Stock reserve valuation"] --> Compare["Compare collateral capacity with adjusted debt"]
    D --> Compare
```

USDC uses spot/EMA entries **13/456** in both pools. PYUSD uses **148/461**. Both composites use a **50 bps** source-spread setting and **7,200 s** source-age setting, and both clamps use the fixed Scope floor of **0.97 USD** and ceiling of **1.00 USD**. KLend applies its own reserve price-age, TWAP, usage and heuristic checks. All three sampled debt reserves have 6 decimals and a 100% borrow factor.

| Pool / debt asset | Stored KLend mark USD/token | Stored age (s) | Scope spot USD/token | Scope EMA USD/token | Borrow cap (base tokens) |
| --- | ---: | ---: | ---: | ---: | ---: |
| xStocks / USDC | 0.99985012 | 52 | 0.99985012 | 0.99985953 | 16,000,000 |
| Sentora xStocks / PYUSD | 0.99997278 | 15,925 | 0.99960355 | 0.99971425 | 32,000,000 |
| Backpack / USDC | 0.99986760 | 86,016 | 0.99985012 | 0.99985953 | 3,000,000 |

The reserve account stores price as an integer divided by `2^60`. Value underlying native units as `native / 10^mintDecimals × stored USD mark`. Before assigning value to a deposit, KLend converts cTokens to underlying using net reserve liquidity divided by outstanding cToken supply, with an initial 1:1 rate when supply or liquidity is zero. Net reserve liquidity includes available plus borrowed assets minus protocol, referrer and pending referrer fees. At the pin, 1 native NVDAx-market cToken represented about **1.000169763586** native NVDAx units. This accounting rate changes with reserve state and interest. The report exposes exact numerator inputs and an unrounded-to-native-units value equivalent. The position calculation has its own integer rounding.

### Kamino route results

Values below come from replay. “Age” is the stored reserve input timestamp relative to the pricing Clock. “Cross quote” divides the two stored marks before risk factors and is descriptive even when a mark is old or the reserve has to be refreshed.

| Pool / collateral | Scope spot / TWAP | UI multiplier | Stored USD / base token | Age (s) | Cross quote, debt / base token | LTV / liq. threshold | Deposit cap (base tokens) | USD price heuristic |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | --- |
| xStocks / AAPLx | 317 / 259 | 1.0038023031 | 356.796510 | 1,325 | 356.849994 | 40% / 50% | 2,000 | 190–400 |
| xStocks / CRCLx | 323 / 263 | 1 | 48.265000 | 52 | 48.272235 | 30% / 40% | 50,000 | 42–78 |
| xStocks / GOOGLx | 326 / 265 | 1.0023772501 | 273.749227 | 116 | 273.790263 | 60% / 70% | 12,000 | 224–520 |
| xStocks / HOODx | 320 / 261 | 1 | 65.780000 | 688 | 65.789861 | 30% / 40% | 12,000 | 54–130 |
| xStocks / MSTRx | 335 / 271 | 1 | 80.025000 | 688 | 80.036996 | 30% / 40% | 90,000 | 65–250 |
| xStocks / NVDAx | 332 / 269 | 1.0017011968 | 149.649150 | 942 | 149.671583 | 55% / 65% | 18,000 | 100–250 |
| xStocks / TSLAx | 338 / 273 | 1 | 380.125000 | 1,325 | 380.181982 | 55% / 65% | 20,000 | 300–520 |
| Sentora / NVDAx | 332 / 269 | 1.0017011968 | 149.649150 | 688 | 149.653224 | 62% / 73% | 102,000 | 100–254 |
| Backpack / MU | 161 / 109 | 1.0001831459 | 615.392646 | 69,682 | 615.474134 | 40% / 60% | 2,500 | 500–2,000 |
| Backpack / SKHY | 162 / 110 | 1 | 113.867610 | 69,682 | 113.882688 | 40% / 60% | 10,000 | 75–250 |
| Backpack / SNDK | 164 / 122 | 8.0000004023 | 613.403070 | 69,682 | 613.484296 | 30% / 50% | 750 | 650–2,500 |

All 11 stored stock values match the corresponding Scope spot values after fixed-point conversion. That agreement is about values. The timestamps, stale flags and price-status bits differ. Stock-reserve max spot age is 300 s for xStocks and 180 s for Backpack. Max TWAP age is 300 s except GOOGLx at 500 s. The configured stock spot/TWAP deviation is 500 bps except CRCLx at 300 bps. The debt reserve limits are 180/240 s for both USDC reserves and 300/300 s for PYUSD, each at 300 bps. All three markets cap each obligation’s allowed borrow value at USD 45,000,000. Replay retains per-reserve quantities and interval settings in native units, including withdrawal/debt flow caps and the outside-elevation-group setting. These quantity and age controls have separate units and scope from the oracle clamps.

## Jupiter Lend

```mermaid
flowchart LR
    EQ["Chainlink v11 equity reports, regular / extended / overnight"] --> Cache["One ChainlinkDataStreamsCache per stock"]
    MUL["Chainlink v10 xStock multiplier and activation"] --> Cache
    Cache --> O["One non-inverted oracle hop, 1e15 quote"]
    O --> U["USDC vault"]
    O --> J["JupUSD vault"]
    U --> M["× live vault supply/debt exchange-price ratio"]
    J --> M
    M --> T["Sanitize, apply collateral factor or liquidation threshold"]
```

The vaults deposit the direct 8-decimal TSLAx or NVDAx mint and borrow a 6-decimal stablecoin. Each configured oracle has one non-inverted `ChainlinkDataStreams` source, with both generic ratio fields set to 1. Each cache lists four feed IDs, one V10 xStock feed and three V11 equity streams identified by session. The V10 IDs equal the TSLAx and NVDAx ChainlinkX feed IDs in Scope. The cache held V10 reference multipliers of **1** for TSLAx and **1.001701196801074** for NVDAx, equal to the effective Token-2022 mint multipliers. The cache supplies the pre-accounting quote. There is no additional mint, wrapper or stablecoin-price hop in these four configured oracle paths.

| Vault | Route | API operate and liquidation quote (debt tokens per base collateral at 1e15 precision) | Quote using stored accounting rates (debt accounting units per collateral accounting unit) |
| ---: | --- | ---: | ---: |
| 77 | TSLAx / USDC | 382.809000000000 | 373.602064916775 |
| 80 | NVDAx / USDC | 151.832858905123 | 148.238210501838 |
| 81 | TSLAx / JupUSD | 382.809000000000 | 373.993506886261 |
| 84 | NVDAx / JupUSD | 151.832858905123 | 148.393373052239 |

The raw onchain cache values are **382809000000000000000** and **151832858905122791550** at 1e18. Integer division by 1,000 exactly reproduces each separately dated API operate and liquidation field at 1e15. The public vault source normalizes native amounts for vault arithmetic and applies absolute bounds to the 1e15-scaled oracle ratio. The position-safety path rejects ratios outside `[1e6, 1e24]`. The liquidation path requires a positive ratio at most `1e24`. Both cap the exchange-price-adjusted ratio used for tick calculations at `1e26`. The vault uses live accrued supply and debt exchange prices and applies **650/1,000** for borrowing or **750/1,000** for the sampled liquidation threshold. The four vaults have a **900/1,000** liquidation max limit and a **300/10,000** liquidation penalty. The stored accounting-rate column uses the two recorded 1e12 exchange prices and shows the arithmetic before the factor. Those rate fields in `VaultState` were last written on November 21. The column is an accounting reference, since current liquidity accrual and position-level tick rounding can change the live result.

Jupiter’s API displayed **0.999563164523 USD/USDC** and **0.999308076004 USD/JupUSD** in its token metadata. Neither divides the oracle quote. Both routes for a stock use the same cache quote despite the different debt issuers. The API reports separate debt-side liquidity caps. Base and maximum borrow limits at capture were **5,339,062.627695 / 10,678,125.255390 USDC** and **5,217,145.713770 / 10,434,291.427540 JupUSD**. Both report a 25% expansion setting over 21,600 s. The limit-growth interval governs borrowing quantity. [Source register](SOURCES.md#solana-pricing-and-change-controls)

## Change controls and trust

| Input | Role-level control and trust | Documented or observed controls |
| --- | --- | --- |
| Stock mints | Token-2022 Scaled UI Amount authority sets the display multiplier. Backed/xStocks and Backpack publish corporate-action treatment for their instruments. | The extension supports immediate or scheduled activation. xStocks documents its own publishing schedule and a recommended venue pause. No minimum onchain timelock or delta cap is evidenced at the token extension layer. |
| Kamino Scope provider input | Chainlink report signers and Pyth publishers provide data; Scope verifies or loads publications, depending on source type. Stablecoin marks depend on both providers and Scope’s fixed bounds. | Freshness, confidence/spread and price-band controls apply at different stages. The captured ChainlinkX multiplier mappings have an 80 bps automatic-approval band, and the three mint-multiplier mappings have 2 bps. The public Scope code documents a 24 h reference period, a potential 24 h pre-activation blackout for larger scheduled changes, and approval by the Scope admin or designated resume authority. These are multiplier controls. The reference price itself can move with the upstream market. |
| Scope mappings and price publication | Scope configuration admin changes mappings, which include source selectors, reference tolerance and bounds. The public code distinguishes the admin, the resume authority and a protective freeze role. | Kamino documents a distinct Scope multisig. Its effective mapping/resume delays for the observed feed were unverified. |
| KLend price selection and reserve risk | The published reserve handler routes ordinary oracle selection, heuristic, age and cap changes through the lending market owner. The emergency role has specified restrictive actions including blocking price use or setting limits to zero. | Kamino’s June publication describes a 4-of-10 market admin with a 12 h timelock and a 2-of-7 emergency council with no timelock. It excludes third-party configurations. The three pools’ effective multisig routing and delays remain unverified. The June disclosure gives 24 h for program upgrades and the newer Kamino ONE/Omni announcement gives 72 h. Which policy governed these deployments at the pricing slot remains open. |
| KLend cToken rate | KLend reserve accounting determines the rate; liquidity activity and accrued interest or fees change its state. Market-level configuration and program upgrades govern the relevant parameters and calculation. | Captured per-reserve deposit, borrow and flow limits are exposure controls. No separate administrative exchange-rate setter, delta cap or rate-update timelock was verified for these cTokens. |
| Jupiter vault oracle and liquidity | The published vault source describes authorized vault admins selecting a new oracle and authorized oracle admins initializing configurations. The newer public Oracle IDL shows separate cache feed and keeper configuration interfaces and a signed refresh interface with verifier accounts. Data integrity depends on Chainlink and refresh availability. | Fluid documents joint Jupiter/Fluid program authority and a **12 h** program-upgrade multisig. Effective delays for replacing a vault oracle, changing a cache’s feed map or managing refresh roles were unverified. The IDL and account/API equality establish interface and quote shape. The exact deployed V10/V11 refresh policy, age limits, multiplier jump guard and session fallback remain open. |
| Jupiter debt and accounting | The same equity/USD cache is used for debts in two different stablecoins. Protocol liquidity and vault rate configuration govern the share-accounting amounts, and stablecoin issuers govern the tokens’ backing and redemption separately. | Source-level absolute ratio sanity bands, liquidation parameters and API debt caps are observable or documented. No independent USDC or JupUSD price feed appears in these four configured oracle paths. |

## Five evidence layers and open questions

1. **Issuer statement.** xStocks and Backpack publish the stock identities and explain corporate-action adjustments. JupUSD describes its reserve model. These statements establish the products’ described economics. [Source register](SOURCES.md#solana-pricing-and-change-controls)
2. **Legal or offering terms.** xStocks describes tracker certificates. Backpack describes Article 8 securities entitlements. The report uses issuer-published classifications and does not independently determine custody, backing, claims, eligibility or redemption rights. [Issuer identity sources](SOURCES.md)
3. **Onchain fact.** The inventory identifies the sampled markets. The later finalized batch provides account owners, mappings, configuration, balances used in cToken rates, price fields, mint state and timestamps. The Jupiter API is a separate protocol publication without an onchain slot. [Replay method](METHOD.md#solana-pricing-method)
4. **Arithmetic.** Decode mantissa/decimal exponent and binary fixed-point marks, derive native-unit ratios and compare onchain cache quotes to published fields. The reader exposes stored state and computes the displayed ratios without invoking a program. [Reader instructions](../README.md#reproduce-solana-pricing)
5. **Interpretation.** Shared providers and anchors create shared price dependencies across distinct lending keys. Reserve and cache values can stay unchanged across updates, so matching values alone do not establish freshness or current borrowing availability. The effective deployment-specific timelocks, scoped signer rules for newer Jupiter cache handlers, and live accrued Jupiter tick marks remain open. No signed report payload was collected, and a published source revision or IDL is not binary verification for a deployed program.
