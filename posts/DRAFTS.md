# Draft X posts

Each heading and evidence line is for Rahil’s local review. Copy only the paragraph under the heading. The links below are relative paths to local RESULTS evidence. The public URL decision is pending. Lengths reserve one space plus 23 weighted characters for a prospective URL.

## How common is stock-backed borrowing?

I found at least 29 markets taking tokenized stocks as collateral on Ethereum, Base and Solana. Among 19 Morpho markets, 8 had under 1 USDC or USDT of observed debt and 14 under 100. Across all 19, the nominal sum was about 14,708 loan-token units.

[Local evidence for Rahil](../docs/RESULTS.md#morpho-debt-size-at-the-inventory-pins)

## The stablecoin changes the quote

At one Base block, one direct V2 Morpho NVDAc market quoted 151.53047041 USDC per token. Aave’s computed NVDAc/USD ÷ USDC/USD cross quote was 151.54923372 USDC per token. Both are before risk weighting.

[Local evidence for Rahil](../docs/RESULTS.md#evm-pricing-results-2026-11-26)

## Where the multiplier enters

On sampled Kamino Backpack routes, Scope multiplies the price per share by the token’s mint multiplier. On sampled xStocks routes, the Chainlink anchor already includes the share adjustment. Applying it twice would misprice the collateral.

[Local evidence for Rahil](../docs/RESULTS.md#solana-pricing-and-governance-at-slot-474280106)

## Where price trust enters

Edel traced inflated Alphabet collateral value to a wrapper conversion. CoinDesk reported that Edel said Chainlink’s underlying quote was accurate. In a separate derivatives incident, Ostium traced bad BTC/USD prices to compromised signing.

[Local evidence for Rahil](../docs/RESULTS.md#historical-reference-cases)

## A stock price and a redemption rate

For tokenized Forward Industries and Galaxy shares on Kamino, Scope multiplies a Pyth share price by a Pyth redemption rate. Both rates were one share per token at the captured slot. The lending reserve marks had older timestamps.

[Local evidence for Rahil](../docs/RESULTS.md#opening-bell-and-strcx-pricing)
