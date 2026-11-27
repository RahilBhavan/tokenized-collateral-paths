# Draft X posts

Copy the draft paragraph and append its public evidence URL. The X length check includes the separating space and the URL’s weighted length.

## Most routes pass the stock price through

Among 45 stock-collateral routes, 25 passed through ordinary stock-feed updates, 15 applied a stock-price rule, 4 bounded only the stock-to-debt ratio, and 1 was unresolved. I couldn’t verify a lending-layer wait for ordinary stock-price moves.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#where-the-rules-apply)

## MAG7 debt and stock collateral

Aave’s MAG7 pool had 8.27M USDC in debt at the snapshot. Only tokenized stocks counted toward collateral value because USDC, the sole non-stock reserve, had a zero collateral factor. The pool total can’t tell us how much each stock backed.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#why-mag7-collateral-attribution-is-stock-only)

## The stablecoin changes the quote

At the same Base block, Aave’s implied NVDAc quote in USDC was about 2 cents higher than one direct Morpho market’s. Aave priced USDC at $0.99988. The Morpho adapter valued it at $1.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#evm-pricing-results-2026-11-26)

## Where the multiplier enters

Kamino’s sampled Backpack routes apply the mint multiplier to the share price. In the sampled xStocks reserves, the Chainlink anchor already includes the adjustment. Kamino uses that mark without a second mint multiplier.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#solana-pricing-and-governance-at-slot-474280106)

## A wrapper conversion can dominate the quote

Edel said the exchange rate between wGOOGLx and GOOGLx was manipulated. CoinDesk reported that wGOOGLx collateral was valued at about 78× what it should have been worth. The wrapper rate is a separate input from the stock price.

[Public evidence](https://github.com/RahilBhavan/tokenized-collateral-paths/blob/main/docs/RESULTS.md#edel-lending-wgooglx)
