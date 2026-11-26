# EVM collateral pricing patterns

The arrows follow valuation from source inputs to the lending protocol. The [trust table](EVM-TRUST.md) records who can change each input, with caps and delays at the relevant layer.

## Morpho V2 with fixed loan quote

```mermaid
flowchart LR
    Equity["Equity USD per share"] --> Feed["Published token USD = equity USD × shares per token"]
    B20["Coinbase B20 multiplier"] --> Feed
    Feed --> Adapter["V2: token USD ÷ assumed loan USD of 1"]
    Adapter --> Blue["Blue: collateral value in loan units × LLTV"]
```

General V2 integer formula:

```text
scale = floor(10^(36 + dLoan − dCollateral + dQuoteFeeds − dBaseFeeds)
              × quoteSample / baseSample)
price = floor(scale × baseAssets × baseAnswer1 × baseAnswer2
                    / (quoteAssets × quoteAnswer1 × quoteAnswer2))
```

The sum of the active feed precisions is `dQuoteFeeds` or `dBaseFeeds`. A missing feed contributes answer 1 and precision 0. A missing vault contributes sample and converted assets of 1. A collateral vault's converted underlying goes in the numerator. A quote-side conversion goes in the denominator. Both vaults are absent in the nine Base Blue V2 markets and the Ethereum STRCon market. The sole feed already includes the issuer multiplier, so Blue prices raw token units. [Reference V2 oracle](https://github.com/morpho-org/morpho-blue-oracles/blob/198d2b149f191d4a07affc8727d27adbaef9ec4d/src/morpho-chainlink/MorphoChainlinkOracleV2.sol), [Chainlink Coinbase methodology](https://docs.chain.link/data-feeds/tokenized-equity-feeds/coinbase)

The same diagram applies to Ethereum STRCon with Ondo’s synthetic shares value in the issuer input. STRCon uses one calculated Chainlink feed and the fixed USDC denominator. `STRCon deployed adapter and feed sources`

## Midnight with two independently priced collateral slots

```mermaid
flowchart LR
    Equity["B20 calculated stock USD per base token"] --> SV2["Stock V2: fixed USDC denominator"]
    U["USDC collateral"] --> UV2["Identity V2: 1 USDC per USDC"]
    SV2 --> Stock["Stock native units × oracle price ÷ 1e36 × stock LLTV"]
    UV2 --> Stable["USDC native units × oracle price ÷ 1e36 × USDC LLTV"]
    Stock --> Cap["Add per-slot debt capacity"]
    Stable --> Cap
    Debt["Compare with position debt units in USDC native units"] --> Cap
```

Midnight keys include maturity and the full collateral-slot configuration. The contract values each active collateral slot in loan native units using its own oracle and applies that slot’s LLTV with a second integer division. The two METAc maturities share a stock adapter. SPCXc has a different stock adapter. All three keys use the same USDC collateral adapter, whose raw price is `1e36`. Loan units are denominated directly in USDC. No stablecoin USD feed divides either slot’s quote. `Verified source map`, [Midnight concepts](https://docs.morpho.org/learn/concepts/midnight/)

## Morpho selector with two V2 legs

```mermaid
flowchart LR
    Stock["TSLA USD per share"] --> Calc["Calculated TSLAon/USD"]
    Ondo["Ondo sValue in shares per token"] --> Calc
    Calc --> Primary["V2 primary, fixed loan USD of 1"]
    Api["Published TSLAon/USD (Ondo API)"] --> Backup["V2 backup, fixed loan USD of 1"]
    Primary --> Selector["Selector: active leg or read fallback"]
    Backup --> Selector
    Selector --> Blue["Blue: value in loan units × LLTV"]
```

Both legs produce Blue's scale. The deployed deviation expression is `floor(abs(primary − backup) × 1e18 / backup)`. A public challenge can move stored selection after the configured challenge interval and a qualifying deviation at acceptance. Healing can return it after the healing interval and reconvergence at acceptance. A normal `price()` reads the current leg, with direct fallback if that leg reverts. `Verified selectors and adapters`, [Chainlink Ondo methodology](https://docs.chain.link/data-feeds/tokenized-equity-feeds/ondo)

## Morpho session-aware Aftermarket mark

```mermaid
flowchart LR
    Feed["Coinbase NVDAc USD per token"] --> Mark["Lower of anchor and usable pool quote"]
    Pool["Aerodrome NVDAc/USDC TWAP and depth"] --> Mark
    Calendar["Trading calendar and freshness budget"] --> Check["Session gates and gap haircut"]
    Status["Live B20 multiplier bounds and transfer status"] --> Check
    Mark --> Check
    Check --> Blue["Accepted: discounted mark in Blue units"]
    Check --> Closed["Untrusted: typed price revert"]
```

The pool quote is in USDC per NVDAc, treated as USD by this adapter. When the pool is usable, `low = min(anchor, pool)`. Otherwise the diagnostic low is the anchor. For a trusted verdict, Blue receives `low × (10,000 − haircutBps) / 10,000`, first rounded in WAD and then scaled into Blue units. During the regular session the haircut is zero. Outside it the configured haircut is `min(25 + 15 × floor(hours closed), 500)` bps when the calendar is available. The alternate diagnostic mark from `peek()` is separate from the price Blue reads. [Verified Aftermarket source](https://sourcify.dev/server/v2/contract/8453/0x1e2b20b4703f97710c2600ea73179c6cd1e00b02?fields=compilation,sources)

## Morpho implementation unresolved

```mermaid
flowchart LR
    Unknown["Upstream inputs and controls unverified"] --> Price["Pinned IOracle.price()"]
    Price --> Blue["Blue: collateral raw × price ÷ 1e36"]
```

At one pin, the return equals the integer ratio of the same NVDAc and USDC answers observed in Aave, in Blue's scale. This is an arithmetic correspondence at a single block. `Pinned inputs and output`

## Aave V4 MAG7 Spoke

```mermaid
flowchart LR
    Equity["Equity USD per share"] --> Feed["Published token USD = equity USD × shares per token"]
    Issuer["Coinbase B20 multiplier"] --> Feed
    Feed --> Reserve["Stock reserve source: positive latestAnswer"]
    Cash["USDC/USD feed"] --> Cap["USDC source: min of quote and cap for positive quote"]
    Shares["Aave supply shares"] --> Assets["Hub previewRemoveByShares: raw stock tokens"]
    Assets --> Value["Stock USD value"]
    Reserve --> Value
    Value --> Risk["Spoke: collateral factor and health"]
    Cap --> Risk
```

Aave uses a USD numeraire. The raw collateral value in the Spoke is `assetsRaw × stockAnswer × 10^(18 − tokenDecimals)`, where an eight-decimal answer makes the value scale `1e26` per USD. `assetsRaw` comes from the Hub's internal supply-share conversion, independent of the issuer multiplier already in the feed. A one-token cross quote in USDC is `stock USD per token / USDC USD per token`, before risk weights. The deployed positive USDC answer is capped. [Aave oracle, Spoke and Hub source](SOURCES.md#evm-pricing-and-change-controls), [Chainlink Coinbase methodology](https://docs.chain.link/data-feeds/tokenized-equity-feeds/coinbase)
