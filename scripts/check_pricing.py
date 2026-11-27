#!/usr/bin/env python3
"""Join the offline price replays to every confirmed market and route."""

import argparse
import json
from pathlib import Path
import subprocess

from check_coverage import morpho_extension, supplemental_routes
from count_markets import EVIDENCE, inventory, market_key
from solana_pricing import chain_indices, replay as solana_replay
from solana_supplemental import replay as supplemental_solana_replay
from route_controls import with_controls


def route_key(row):
    return tuple(row[field] for field in ("venue", "chain", "market_id", "route_id", "collateral", "debt"))


def morpho_row(market, anchor):
    collateral, debt = market["pair"].split("/")
    path = market["path"]
    return {
        "venue": "Morpho Blue", "chain": market["chain"], "market_id": market["marketId"],
        "route_id": market["blue"], "collateral": collateral, "debt": debt, "anchor": anchor,
        "pattern": market["pattern"], "debt_per_collateral": market["loanPerCollateral"],
        **({"price_error": path["priceRevert"]["errorName"]} if "priceRevert" in path else {}),
    }


def evm_rows(baseline, supplemental):
    anchors = supplemental["anchors"]
    for market in baseline["morpho"]:
        row = morpho_row(market, anchors[str(market["chain"])])
        regular = baseline["regularSession"]
        if row["market_id"] == regular["marketId"] and row["chain"] == regular["chain"]:
            row["alternate_quote"] = {
                "anchor": regular["anchor"], "debt_per_collateral": regular["loanPerCollateral"],
            }
        yield row
    yield morpho_row(supplemental["strcon"], anchors["1"])
    for market in supplemental["midnight"]:
        for slot in market["collateralParams"]:
            if slot["symbol"] == "USDC":
                continue
            yield {
                "venue": "Morpho Midnight", "chain": 8453, "market_id": market["marketId"],
                "route_id": market["core"], "collateral": slot["symbol"], "debt": "USDC",
                "anchor": anchors["8453"], "pattern": "midnight_v2",
                "debt_per_collateral": slot["loanPerCollateral"],
            }
    aave = baseline["aave"]
    for reserve in aave["reserves"]:
        if reserve["label"] != "USDC":
            yield {
                "venue": "Aave V4", "chain": 8453, "market_id": aave["spoke"].lower(),
                "route_id": str(reserve["id"]), "collateral": reserve["label"], "debt": "USDC",
                "anchor": anchors["8453"], "pattern": "usd_cross_quote",
                "debt_per_collateral": reserve["usdcPerToken"],
            }


def solana_rows(report):
    anchor = report["pricing_account_snapshot"]
    kamino = report["kamino"]

    def spot(reserve_address):
        reserve = kamino["reserves"][reserve_address]
        index, = chain_indices(reserve["spot_chain"])
        entries = kamino["scope_feeds"][reserve["scope"]]["entries"]
        return entries[index], entries

    for route in kamino["routes"]:
        equity, _ = spot(route["route_id"])
        reserve = kamino["reserves"][route["route_id"]]
        if not (0 < reserve["heuristic"]["lower"] < reserve["heuristic"]["upper"]
                and reserve["max_spot_age_s"] and reserve["twap_divergence_bps"]):
            raise ValueError("Unexpected Kamino stock reserve mark validation")
        debt, entries = spot(route["debt_reserve"])
        if (debt["type"] != "CappedFloored"
                or any((entries[debt[field]]["fixed_value"], entries[debt[field]]["fixed_exponent"])
                       != (value, 12) for field, value in
                       (("floor", 970_000_000_000), ("cap", 1_000_000_000_000)))):
            raise ValueError("Unexpected Kamino debt quote band")
        detail = route.get("price_path", {})
        anchored = equity["type"] == "CappedFloored" and equity["cap"] == equity["floor"]
        yield {
            **route, "anchor": anchor, "pattern": detail.get("pattern", "klend_scope"),
            "stock_scope_anchored": anchored,
            "quote_kind": "stored_marks_before_risk_factors",
            "debt_per_collateral": route["stored_debt_per_collateral_before_factors"],
        }
    for vault in report.get("jupiter", []):
        yield {
            "venue": "Jupiter Lend", "chain": vault["chain"], "market_id": vault["market_id"],
            "route_id": vault["route_id"], "collateral": vault["collateral"],
            "debt": vault["debt"], "anchor": anchor, "pattern": "jupiter_equity_cache",
            "quote_kind": "oracle_before_accounting_rates",
            "debt_per_collateral": vault["cache_quote_debt_per_collateral"],
        }


def coverage(expected, observed):
    eligible = {route_key(row) for row in expected if row["status"] == "verified"}
    priced = {}
    for row in observed:
        key = route_key(row)
        if key in priced:
            raise ValueError(f"Duplicate pricing route {key}")
        if row["debt_per_collateral"] is None and not (
                row.get("price_error") and row.get("alternate_quote", {}).get("debt_per_collateral")):
            raise ValueError(f"Missing pricing observation for {key}")
        priced[key] = row
    missing, extra = eligible - priced.keys(), priced.keys() - eligible
    if missing or extra:
        raise ValueError(f"Pricing coverage mismatch. Missing {sorted(missing)}. Extra {sorted(extra)}.")
    markets = {market_key(row) for row in priced.values()}
    return {"confirmed_market_count": len(markets), "priced_route_count": len(priced),
            "routes": list(priced.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evm-reader-dir", type=Path, required=True,
                        help="Directory holding the EVM readers and installed viem dependency")
    args = parser.parse_args()

    def evm(filename):
        return json.loads(subprocess.check_output(
            ["node", args.evm_reader_dir / filename, "--replay"], text=True))

    baseline, supplemental = evm("read.mjs"), evm("supplemental.mjs")
    solana = solana_replay(EVIDENCE)
    observed = [*evm_rows(baseline, supplemental), *solana_rows(solana),
                *solana_rows(supplemental_solana_replay(EVIDENCE))]
    strcon, _ = morpho_extension()
    expected = inventory(EVIDENCE) + supplemental_routes(strcon)
    print(json.dumps(with_controls(coverage(expected, observed)), indent=2))


if __name__ == "__main__":
    main()
