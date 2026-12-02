# Roadmap: Tokenized-stock collateral price paths

Updated 2026-11-28 after the round-five repair. Planning only. Effort: S up to 3 days, M 1–2 weeks, L 3+ weeks.

**Current state.** 45 lending routes mapped across five venues (Morpho Blue including Aftermarket, Morpho Midnight, Aave MAG7, Kamino, and Jupiter Lend). 25 accept ordinary stock-price moves with no verified lender-side jump cap, and no lending-layer timelock was found for ordinary updates. Round 5 scored 9/10; its agent gaps are closed in the round-five repair (awaiting the round-six independent review). The Aave AccessManager's account-independent bounds are read at Base block 62,656,321: target-admin delay 0 s, configurator open, role 400 grant delay 0 s, and the price-source selector maps to role 400. The per-account execution delay of a role 400 holder and real-world enforcement are still open.

**The bar.** Chainlink and Pyth publish the feeds, and issuers (Coinbase B20, Ondo, Backed) set multipliers. Lending protocols' risk curators publish parameters per market, but **no public registry was found** that shows, for every tokenized-stock market, the full path from quote to collateral price with who can change each input and how fast. RWA.xyz covers assets, not oracle paths ([platform overview](https://app.rwa.xyz/platform-overview), accessed 2026-11-28). The Chaos Labs and Steakhouse searches returned nothing usable, so check them before claiming a gap against curator tooling.

## Single change that most raises the ceiling

Turn the study into a **live price-path registry with a change watcher**. A machine-readable route file per market (inputs, multiplier source, caps, admins, delays) is regenerated from chain reads. An alert-style diff fires whenever a feed, admin role, cap or delay changes. Risk curators and auditors would use that, and a static study they would only read once.

## Ranked features

| # | Feature | Impact | Effort | Needs |
|---|---|---|---|---|
| 1 | ~~Read the AccessManager bound; record or delete the uncited review~~ Done (round 4); role mapping added in round 5 | 3 | S | No |
| 2 | Route registry JSON plus schema, regenerated from chain reads | 5 | M | No |
| 3 | Config-change watcher (role grants, feed swaps, cap and delay edits) | 5 | M | Rahil approves any scheduled run |
| 4 | Gap-move replay: past earnings gaps run through each route | 4 | M | Historical stock prices: use free daily data or flag paid intraday data |
| 5 | Market discovery for newly listed tokenized-stock markets | 4 | M | No |
| 6 | Coverage: Euler, Jupiter Lend and other protocols with public configs | 3 | M | Solana archive reads may need paid RPC: flag |
| 7 | Static registry site with one card per route | 3 | S–M | Rahil approves publishing |

1. **Close the gaps (done).** `getTargetAdminDelay`, `isTargetClosed`, `getRoleGrantDelay(400)`, `getTargetFunctionRole` and `getRoleAdmin(400)` are pinned at a block and replayed publicly, and the uncited review claim is gone.
2. **Registry.** *Proof:* regenerating from the pinned blocks reproduces the 25/15/4/1 classification exactly. A schema test rejects routes without a cited admin and delay.
3. **Watcher.** *Proof:* replayed over historical blocks, it detects every known config change in the study's history. A synthetic change on a fork is detected and classified.
4. **Gap-move replay.** *Build:* take real overnight gaps (for example the largest MAG7 earnings gaps) and compute what each route's oracle would have reported and which positions would have crossed liquidation thresholds at the pinned parameters. *Proof:* hand-checked on two routes, and results stated as "under pinned parameters", not as predictions.
5. **Discovery.** *Proof:* finds every market listed in the protocols' own public registries at a block, with misses listed.
6. **Coverage.** Each added protocol lists its covered and uncovered markets.
7. **Site.** Values equal the registry JSON, with no third-party requests.

## Non-goals

No exploit development, no claim that a route is unsafe, and no trading or lending advice. Report findings to protocols before publishing anything that looks like a vulnerability.
