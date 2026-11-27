# Draft X posts

Copy the draft paragraph and append its public evidence URL. The X length check includes the separating space and the URL’s weighted length.

## Most routes pass the stock price through

Among 45 stock-collateral routes, 25 passed through ordinary stock-feed updates, 15 applied a stock-price rule, 4 bounded only the stock-to-debt ratio, and 1 was unresolved. I couldn’t verify a lending-layer wait for ordinary stock-price moves.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#where-the-rules-apply)

## MAG7 debt and stock collateral

Aave’s MAG7 pool had 8.27M USDC in debt at the snapshot. Only tokenized stocks counted toward collateral value because USDC, the sole non-stock reserve, had a zero collateral factor. The pool total can’t tell us how much each stock backed.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#debt-size-by-venue)

## The stablecoin changes the quote

About 2 cents more per NVDAc at the same Base block. I divided Aave’s NVDAc/USD feed by its USDC/USD feed. The resulting USDC quote was higher than one direct Morpho market’s, which valued USDC at $1.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#evm-pricing-results-2026-11-26)

## Where the multiplier enters

Kamino’s sampled Backpack routes multiply the price per share by the token’s mint multiplier. On the sampled xStocks routes, the Chainlink anchor comes with that adjustment built in. Applying it twice would misprice the collateral.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#solana-pricing-and-governance-at-slot-474280106)

## A wrapper conversion can dominate the quote

Edel reported a wGOOGLx collateral mark of about 78× its actual value after “manipulation of the wrapped xStocks exchange rate between wGOOGLx and GOOGLx.” The conversion rate is a separate input from the stock price.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#edel-lending-wgooglx)
