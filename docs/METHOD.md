# Kill-test method

The unit is an independently configured onchain lending market in which an issuer-identified token referencing an individual listed company share contributes borrowing capacity. Match the chain and token address or mint to the issuer or network registry. Use the protocol's listing and state to establish the collateral role. This includes documented wrappers when the issuer identifies the wrapper address. ETF-only exposure, synthetic price exposure, debt-only listings, spot liquidity and derivatives margin do not qualify. One borrower pool can support many qualifying stocks and debt assets while contributing one market to the count.

Use keyless public GETs, read-only query POSTs, and ordinary RPC state reads. The saved API projections retain the endpoint and selected original fields. For EVM calls the snapshots include target, calldata, block tag and raw response. Solana includes the exact account request and raw account data, with the finalized response slot. The replay is offline. Protocol APIs are dated captures with their own update cadence and are not treated as block-pinned.

## Anchors

| Chain | Finalized height | UTC chain time | Source |
| --- | ---: | --- | --- |
| Ethereum | 26,501,494 (`0x1946176`) | 2026-11-26 19:34:47 | `Morpho RPC`, `Euler RPC` |
| Base | 62,656,321 (`0x3bc0f41`) | 2026-11-26 19:33:59 | `Aave RPC`, `Morpho RPC` |
| Solana | 474,271,402 | 2026-11-26 19:50:17 | `Finalized account batch` |

The EVM snapshots retain block hashes. The Solana time comes from a separate `getBlockTime` for the response slot. The captures are independently anchored and span part of one UTC day.

Live spot checks reproduced the Aave reserve count and SPCXc collateral factor on Base PublicNode. Ethereum dRPC reproduced one Morpho parameter/state pair and Euler's zero borrow LTV at the same Ethereum block. Ethereum PublicNode served the collection and returned HTTP 403 on the later spot check.

## Venue rules

| Venue | Count key | Required evidence |
| --- | --- | --- |
| Morpho Blue, Ethereum and Base | Chain ID + Blue deployment + 32-byte market ID | The Morpho index discovers candidates from exact issuer addresses, with one symbol-search control. Match `idToMarketParams` to the index and issuer token. Require a created market, positive LLTV, a configured oracle, outstanding debt assets and shares, and loan supply greater than debt at the pin. This stricter threshold leaves unused but potentially borrowable configurations out. |
| Aave V4, Base | Chain ID + MAG7 Spoke address | Enumerate all spoke reserves. Eligible stock requires positive collateral factor, positive add cap, supplied assets, and active, unfrozen, unpaused and unhalted configuration. Require active USDC borrowing with a draw cap and outstanding USDC debt. Each stock reserve has its own settings inside the same Spoke. |
| Kamino, Solana | Lending market account | Match reserve owner, account type, parent market, issuer mint and API LTV. Check an active stock reserve with positive LTV and deposit limit and a positive outside-elevation-group borrow limit. Pair it with an active, funded USDC or PYUSD reserve in the pool showing debt and available liquidity below the debt cap. Check the parent market's emergency and borrow-disabled flags. Elevation-only routes require separate evidence. |
| Jupiter Lend, Solana | VaultConfig account | Match vault owner, ID, collateral mint, debt mint and positive onchain collateral factor to a visible borrow vault with positive borrowable balance and debt in Jupiter's dated API. Each vault separately configures its collateral/debt pair. |

Morpho's API query and variables are in `morpho-api.json`. The address set covers the eight MAG7 Spoke stocks, the two other issuer-identified Coinbase stocks in Base's registry, a bounded group of Ondo Ethereum stocks and ETFs, and exact EVM xStocks and issuer wrapper addresses for the xStocks sampled on Solana. The symbol query feeds the exclusion checks. Morpho Midnight and unsampled tokens remain open. Aave V3 Base uses its own pinned `getReservesList` for bounded negative evidence. Euler uses the app's TSLAon collateral and PYUSD lender vault addresses, matches the collateral vault's underlying asset to Ondo's address, and checks the borrow LTV on the lender vault.

For replay, the EVM words follow the linked protocol interfaces. The Solana account reader validates owner, size and discriminator before decoding little-endian fields. Kamino uses the lending-market and reserve layouts, including reserve market and mint pubkeys at bytes 32 and 128, and the reserve config starting at byte 4856. Jupiter uses the packed `VaultConfig` layout, including the factor at byte 14 and mints at bytes 154 and 186. All offsets include the eight-byte discriminator.

## Evidence layers

- **Issuer statement.** The date-stamped identity snapshot retains issuer or chain registry mappings for Coinbase, Ondo, xStocks and Backpack. See `issuer-identities.json`.
- **Offering terms.** Issuer material distinguishes Coinbase share-backed certificates, Ondo equity-linked products, Backed tracker certificates and Backpack tokenized security entitlements. The count uses the reference instrument and token identity. It makes no independent legal determination or conclusion about shareholder rights.
- **Onchain fact.** The pinned config and usage fields support the per-venue checks above. Jupiter's available liquidity and debt come from the protocol API. Positive pooled debt demonstrates lending activity in the pool and does not attribute that debt to a specific collateral reserve.
- **Arithmetic.** Deduplicate qualifying route rows by canonical market key. Keep exact integer amounts and fixed-point factors in the inventory.
- **Interpretation.** At least five verified keys authorize the broader analysis. A lower bound below five would be inconclusive while there are open leads. A zero field or an absent reserve has meaning only for the tested contract, field and anchor.

[Source register](SOURCES.md)
