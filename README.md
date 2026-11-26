# Tokenized-stock collateral

Who can change the oracle price, wrapper exchange rate or multiplier used to value tokenized stock collateral? Which controls cap a change or delay it?

The 2026-11-26 kill test verified **at least 23 independently configured lending markets**. The five-market threshold was met. The next slice can map pricing and governance across venues.

## Reproduce offline

From the repository root, use Python 3.10 or later.

```sh
python3 scripts/count_markets.py
python3 scripts/count_markets.py --inventory
python3 -m unittest discover -s scripts -v
(cd evidence/2026-11-26 && sha256sum -c SHA256SUMS)
```

The dated `inventory` contains canonical market IDs and route-level decisions. See [results](docs/RESULTS.md), [method](docs/METHOD.md) and [sources](docs/SOURCES.md).

The count covers a bounded set of public, read-only sources and pinned chain state. It measures configured borrowing eligibility with usage evidence. It leaves unresolved listings open and excludes ETF-only routes. Wallet-level availability and the pricing and governance paths are outside this slice.
