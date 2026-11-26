#!/usr/bin/env python3
"""Capture and replay the two supplemental Kamino pools at one finalized slot."""

import argparse
from fractions import Fraction
import json
from pathlib import Path

from check_coverage import kamino_extension, kamino_identities
from count_markets import (
    EVIDENCE, KLEND, KAMINO_DEBT_MINTS, account, kamino_debt_is_active, load, solana_accounts, uint,
)
from solana_pricing import (
    RPC, capture_rows, chain_indices, decimal, kamino_report, key_at, named_data,
    plan, pricing_accounts, reserve, scope_entries,
)

FILE = "supplemental-solana-rpc"
RAYDIUM = "CAMMCzo5YL8w4VFF8KVHrK22GGUsp5VTaW7grrKgrWqK"
ELIGIBILITY = ("superstate-coverage", "strcx-coverage")


def cohort(directory):
    rows, mints, pins = [], {}, {}
    for name in ELIGIBILITY:
        seed = load(name, directory)
        accounts = solana_accounts(seed["accounts"])
        for (_, mint), symbol in kamino_identities(seed).items():
            mints[mint] = symbol
        routes = [row for row in kamino_extension(name, directory) if row["status"] == "verified"]
        market, = {row["market_id"] for row in routes}
        pins[market] = seed["accounts"]["result"]["context"]["slot"]
        market_data = account(accounts, market, KLEND, "LendingMarket", 4664)
        response, = seed["api"]["reserves"]
        for row in routes:
            # Opening Bell lists two USDC reserves. Resolve the active reserve
            # at the eligibility pin instead of picking by symbol alone.
            debt_mint, = (mint for mint, symbol in KAMINO_DEBT_MINTS.items() if symbol == row["debt"])
            debt_reserve, = (
                node["reserve"] for node in response["data"]
                if node["liquidityTokenMint"] == debt_mint
                and kamino_debt_is_active(market_data, account(accounts, node["reserve"], KLEND, "Reserve", 8624))
            )
            rows.append({**row, "debt_reserve": debt_reserve})
    return rows, mints, pins


def dependencies(rows, accounts=None):
    keys = plan(rows, accounts)
    if accounts is None or not keys <= accounts.keys():
        return keys
    for row in rows:
        for address in (row["route_id"], row["debt_reserve"]):
            info = reserve(accounts, address, row["market_id"])
            indices = chain_indices(info["spot_chain"]) + chain_indices(info["twap_chain"])
            book = scope_entries(accounts, info["scope"], indices)
            keys.update(entry["account"] for entry in book["entries"].values()
                        if entry["type"].startswith("RaydiumAmmV3"))
    return keys


def entry_price(entry):
    return Fraction(entry["value"], 10**entry["exponent"])


def raydium_reference(accounts, entry, collateral, debt):
    address = entry["account"]
    data = named_data(accounts, address, RAYDIUM, "PoolState")
    if len(data) != 1544:
        raise ValueError(f"Unexpected Raydium pool layout for {address}")
    mint_a, mint_b = key_at(data, 73), key_at(data, 105)
    decimals_a, decimals_b = data[233:235]
    sqrt_price_x64 = uint(data, 253, 16)
    if entry["type"] == "RaydiumAmmV3AtoB":
        base, quote = mint_a, mint_b
        base_decimals, quote_decimals = decimals_a, decimals_b
        sqrt_in_direction = sqrt_price_x64
    else:
        base, quote = mint_b, mint_a
        base_decimals, quote_decimals = decimals_b, decimals_a
        sqrt_in_direction = 2**128 // sqrt_price_x64
    if (base, quote) != (collateral["mint"], debt["mint"]):
        raise ValueError(f"Unexpected Raydium price direction for {address}")
    x64_price = (sqrt_in_direction**2 >> 64) * 10**base_decimals // 10**quote_decimals
    value = (x64_price * 10**entry["exponent"]) >> 64
    price = Fraction(value, 10**entry["exponent"])
    return {"account": address, "base_mint": base, "quote_mint": quote,
            "sqrt_price_x64": sqrt_price_x64, "pool_state_quote": decimal(price),
            "pool_state_value_at_scope_exponent": value, "scope_exponent": entry["exponent"],
            "pool_state_matches_scope": value == entry["value"],
            "cached_scope_quote": decimal(entry_price(entry))}


def replay(directory):
    rows, mints, pins = cohort(directory)
    accounts, snapshot = pricing_accounts(load(FILE, directory))
    if set(accounts) != dependencies(rows, accounts) or any(value is None for value in accounts.values()):
        raise ValueError("Supplemental pricing capture lacks the complete account set")
    if snapshot["slot"] < max(pins.values()):
        raise ValueError("Supplemental pricing slot predates the eligibility pins")
    kamino = kamino_report(accounts, rows, mints, snapshot["clock_time"])
    symbols = {item["pyth_lazer_id"]: item for item in load("supplemental-pyth-symbols", directory)["data"]}
    for row in kamino["routes"]:
        collateral = kamino["reserves"][row["route_id"]]
        debt = kamino["reserves"][row["debt_reserve"]]
        entries = kamino["scope_feeds"][collateral["scope"]]["entries"]
        index, = chain_indices(collateral["spot_chain"])
        spot = entries[index]
        debt_entries = kamino["scope_feeds"][debt["scope"]]["entries"]
        debt_index, = chain_indices(debt["spot_chain"])
        row["scope_spot_debt_per_collateral"] = decimal(entry_price(spot) / entry_price(debt_entries[debt_index]))
        if spot["type"] == "MultiplicationChain":
            rate, equity = (entries[i] for i in spot["sources"])
            rate_symbol, equity_symbol = (symbols[leg["feed_id"]] for leg in (rate, equity))
            if (rate["type"], equity["type"], rate_symbol["asset_type"], equity_symbol["symbol"]) != (
                    "PythLazer", "PythLazer", "crypto-redemption-rate", f"Equity.US.{row['collateral']}/USD"):
                raise ValueError(f"Unexpected Opening Bell price path for {row['route_id']}")
            product = entry_price(rate) * entry_price(equity)
            row["price_path"] = {
                "pattern": "pyth_equity_times_redemption_rate",
                "redemption_rate_feed": rate_symbol,
                "equity_feed": equity_symbol,
                "scope_product_from_cached_legs": decimal(product),
                "product_matches_scope": product == entry_price(spot),
            }
        elif spot["type"] == "CappedFloored" and spot["cap"] == spot["floor"]:
            candidate = entries[spot["source"]]
            anchor = entries[spot["cap"]]
            amm, = (entries[i] for i in candidate["sources"] if entries[i]["type"].startswith("RaydiumAmmV3"))
            if (anchor["type"] != "ChainlinkX" or candidate["type"] != "MostRecentOf"
                    or spot["cap"] not in candidate["sources"]):
                raise ValueError(f"Unexpected Scope anchor for {row['route_id']}")
            row["price_path"] = {
                "pattern": "chainlink_anchored_raydium_composite",
                "anchor_usd_per_token": decimal(entry_price(anchor)),
                "scope_spot_matches_anchor": entry_price(spot) == entry_price(anchor),
                "candidate_cached_value": decimal(entry_price(candidate)),
                "raydium": raydium_reference(accounts, amm, collateral, debt),
            }
        else:
            raise ValueError(f"Unsupported supplemental Scope spot type for {row['route_id']}")
    return {"inventory_slots": pins, "pricing_account_snapshot": snapshot, "kamino": kamino}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--replay", action="store_true")
    parser.add_argument("--rpc", default=RPC, help="Keyless Solana RPC for live capture")
    parser.add_argument("--evidence", type=Path, default=EVIDENCE)
    args = parser.parse_args()
    if args.capture:
        rows, _, _ = cohort(args.evidence)
        result = capture_rows(rows, args.rpc, dependencies)
    else:
        result = replay(args.evidence)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
