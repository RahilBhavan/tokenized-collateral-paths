# Draft X posts

## How common is stock-backed borrowing?

I verified [at least 29 onchain lending markets](../docs/RESULTS.md) that take tokenized stocks as collateral across Ethereum, Base and Solana. They include issuer-registered shares and third-party trackers. The same stock can show up in several distinct borrowing markets.

## The stablecoin changes the quote

At the same Base block, Morpho and Aave read the same NVDAc feed. The resulting quotes were [151.53047041 and 151.54923372 USDC per token](../docs/RESULTS.md#evm-pricing-results-2026-11-26), respectively, before risk weighting. Aave also priced USDC in dollars.

## Where the multiplier enters

On Kamino, the sampled Backpack stock routes multiply a share price by the token’s mint multiplier. The sampled xStocks routes use an anchor that already includes its multiplier. Applying it again would count the adjustment twice. [Solana results](../docs/RESULTS.md#solana-pricing-and-governance-at-slot-474280106)

## Where price trust enters

Edel traced inflated Alphabet collateral value to a wrapper conversion. In a separate derivatives incident, Ostium traced unauthorized BTC/USD prices to compromised signing infrastructure. [Historical results](../docs/RESULTS.md#historical-reference-cases)

## A stock price and a redemption rate

Kamino’s Opening Bell prices tokenized Forward Industries and Galaxy shares using two Pyth inputs: the listed share price and the token’s redemption rate. Both rates were [one share per token at the captured slot](../docs/RESULTS.md#opening-bell-and-strcx-pricing). The Scope feed and the lending reserve carried different timestamps.
