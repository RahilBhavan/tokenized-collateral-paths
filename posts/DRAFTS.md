# Draft X posts

Copy only the paragraph under a heading. Each draft links to its public evidence. The length check reserves one space and 23 weighted characters for a prospective URL.

## How much debt sits in markets that accept stock collateral?

I found 29 onchain lending markets that accept tokenized stocks. Aave’s MAG7 pool alone recorded 8.27M USDC in debt. That’s the pool total. The snapshot doesn’t say how much each stock backed.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#debt-size-by-venue)

## The stablecoin changes the quote

About 2 cents more per NVDAc at the same Base block. I divided Aave’s NVDAc/USD feed by its USDC/USD feed. The resulting USDC quote was higher than one direct Morpho market’s, which valued USDC at $1.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#evm-pricing-results-2026-11-26)

## Where the multiplier enters

Kamino’s sampled Backpack routes multiply the price per share by the token’s mint multiplier. On the sampled xStocks routes, the Chainlink anchor comes with that adjustment built in. Applying it twice would misprice the collateral.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#solana-pricing-and-governance-at-slot-474280106)

## A wrapper conversion can dominate the quote

Edel said manipulation of its wrapper exchange rate left wGOOGLx collateral valued at roughly 78×. A lender that prices wrapper shares depends on both the underlying quote and the wrapper conversion.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#edel-lending-wgooglx)

## Which price does the rule constrain?

I traced 45 stock-collateral routes. In 22, the lending price path included a bound on the stablecoin debt quote. Those bounds govern how the loan is valued. The stock mark follows its own rules.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#where-the-rules-apply)
