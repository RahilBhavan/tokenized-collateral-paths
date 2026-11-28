#!/usr/bin/env python3
"""Recompute published aggregates and optionally fetch selected pinned Base observations."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, ROUND_DOWN, localcontext
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

from check_coverage import AAVE_DEBT, KAMINO_DEBT
from check_pricing import route_key
from count_markets import market_key


EVIDENCE = Path(__file__).resolve().parents[1] / "evidence" / "2026-11-26"
STOCK_CONTROLS = {"stock_quote_anchor", "stock_quote_acceptance", "stock_reserve_validation"}
# getTargetAdminDelay, isTargetClosed, getRoleGrantDelay, getTargetFunctionRole, getRoleAdmin
ACCESS_MANAGER_SELECTORS = ("0x4c1da1e2", "0xa166aa89", "0x12be8727", "0x6d5115bd", "0x530dd456")
# (fetched label, analysis.json series, decimal exponent of the published mantissa)
PUBLISHED_FETCH_FIELDS = (
    ("base_blue_price_raw", "base_blue_nvdac_usdc_per_token", -34),
    ("mag7_nvdac_price_raw", "mag7_nvdac_usd_per_token", -8),
    ("mag7_usdc_price_raw", "mag7_usdc_usd_per_token", -8),
    ("mag7_usdc_debt_raw", "mag7_usdc_debt", -6),
    ("base_level_1_queue_delay_s", "base_level_1_queue_delay_s", 0),
    ("access_manager_configurator_target_admin_delay_s",
     "access_manager_configurator_target_admin_delay_s", 0),
    ("access_manager_configurator_target_closed", "access_manager_configurator_target_closed", 0),
    ("access_manager_role_400_grant_delay_s", "access_manager_role_400_grant_delay_s", 0),
    ("access_manager_price_source_selector_role", "access_manager_price_source_selector_role", 0),
    ("access_manager_role_400_admin_role", "access_manager_role_400_admin_role", 0),
)
STOCK_PRICE_CLASSES = {"pass_through", "stock_price_rule", "pair_ratio_only", "unresolved"}


def stock_price_class(controls):
    if "unknown" in controls:
        return "unresolved"
    if STOCK_CONTROLS.intersection(controls):
        return "stock_price_rule"
    if "absolute_pair_ratio" in controls:
        return "pair_ratio_only"
    return "pass_through"


def debt_at_least_100_by_asset_and_stock_price_class(markets, routes):
    """Join measured debt to stock routes, counting each qualifying market once."""
    prices_by_market = defaultdict(lambda: defaultdict(set))
    seen_routes = set()
    for route in routes:
        key = market_key(route)
        assets = route["debt"].split("/")
        if not all(assets) or len(set(assets)) != len(assets):
            raise ValueError("Invalid pricing route loan assets in debt cross-tab")
        route_id = route["route_id"] if key[1] == "solana" else route["route_id"].lower()
        identity = route_key({**route, "market_id": key[3], "route_id": route_id,
                              "debt": "/".join(sorted(assets))})
        if identity in seen_routes:
            raise ValueError("Duplicate pricing route in debt cross-tab")
        seen_routes.add(identity)
        price_class = stock_price_class(route["control_classes"])
        for asset in assets:
            prices_by_market[key][asset].add(price_class)

    counts = Counter()
    pooled = Counter()
    seen_markets = set()
    for row in markets:
        key = market_key({**row, "route_id": row["deployment"]})
        if key in seen_markets:
            raise ValueError("Duplicate debt market in debt cross-tab")
        seen_markets.add(key)
        amounts = row["amounts"]
        prices = prices_by_market.get(key, {})
        if not amounts or set(amounts) != set(prices):
            raise ValueError("Debt and pricing assets or market keys differ in debt cross-tab")
        qualifying = []
        pooled_debt = False
        for asset, amount in amounts.items():
            raw, decimals = amount["raw"], amount["decimals"]
            if type(raw) is not int or raw <= 0 or type(decimals) is not int or not 0 <= decimals <= 255:
                raise ValueError("Invalid debt amount in debt cross-tab")
            if raw >= 100 * 10**decimals:
                qualifying.append(asset)
                pooled_debt |= amount["basis"] in {AAVE_DEBT, KAMINO_DEBT}
        if qualifying:
            classes = set().union(*(prices[asset] for asset in qualifying))
            cell = tuple(sorted(qualifying)), tuple(sorted(classes))
            counts[cell] += 1
            pooled[cell] += pooled_debt
    if seen_markets != prices_by_market.keys():
        raise ValueError("Debt and pricing market keys differ in debt cross-tab")
    return [{"loan_assets": list(assets), "stock_price_classes": list(classes),
             "market_keys": count, "pooled_keys": pooled[assets, classes]}
            for (assets, classes), count in sorted(counts.items())]


def check_published_cross_tab(cross_tab, at_least_100):
    seen = set()
    for row in cross_tab:
        assets = tuple(row["loan_assets"])
        classes = tuple(row["stock_price_classes"])
        count, pooled = row["market_keys"], row["pooled_keys"]
        cell = assets, classes
        if (not assets or not all(assets) or assets != tuple(sorted(set(assets)))
                or not classes or classes != tuple(sorted(set(classes)))
                or not set(classes) <= STOCK_PRICE_CLASSES or cell in seen
                or type(count) is not int or type(pooled) is not int or not 0 <= pooled <= count or count == 0):
            raise ValueError("Invalid published debt cross-tab cell")
        seen.add(cell)
    if sum(row["market_keys"] for row in cross_tab) != at_least_100:
        raise ValueError("Published debt cross-tab must reconcile to the 100-unit floor")


def read_json(path):
    return json.loads(path.read_text())


def rebuild(analysis):
    with localcontext() as ctx:
        ctx.prec = 50
        selected = analysis["selected_findings"]
        blue = Decimal(selected["base_blue_nvdac_usdc_per_token"])
        cross = Decimal(selected["mag7_nvdac_usd_per_token"]) / Decimal(selected["mag7_usdc_usd_per_token"])
        delta = cross - blue
        counts = Counter()
        price_classes = Counter()
        cohorts = {}
        for row in analysis["cohorts"]:
            if row["name"] in cohorts or len(set(row["controls"])) != len(row["controls"]) or row["routes"] <= 0:
                raise ValueError(f"Invalid route cohort {row['name']}")
            cohorts[row["name"]] = row["routes"]
            price_classes[stock_price_class(row["controls"])] += row["routes"]
            for control in row["controls"]:
                counts[control] += row["routes"]
        debt = analysis["debt_bins"]
        markets = sum(analysis["market_counts"].values())
        if sum(row[field] for row in debt for field in ("under_1", "from_1_under_100", "at_least_100")) != markets:
            raise ValueError("Published debt bins must cover the full market count")
        at_least_100 = sum(row["at_least_100"] for row in debt)
        cross_tab = analysis["debt_at_least_100_by_asset_and_stock_price_class"]
        check_published_cross_tab(cross_tab, at_least_100)
        return {
            "observation_date_utc": analysis["as_of_utc"],
            "initial_market_count": analysis["market_counts"]["initial"],
            "confirmed_market_count": markets,
            "priced_route_count": sum(cohorts.values()),
            "route_cohorts": cohorts,
            "control_counts": dict(sorted(counts.items())),
            "stock_quote_bound_or_gate": price_classes["stock_price_rule"],
            "absolute_pair_ratio_only": price_classes["pair_ratio_only"],
            "no_stock_quote_classified_bound_or_gate": price_classes["pass_through"],
            "keys_at_least_100_debt_units": at_least_100,
            "debt_at_least_100_by_asset_and_stock_price_class": cross_tab,
            "morpho_keys_below_one_loan_unit": sum(row["under_1"] for row in debt if row["venue"].startswith("Morpho ")),
            "nvdac_computed_aave_usdc_per_token": str(cross.quantize(Decimal("0.00000001"), rounding=ROUND_DOWN)),
            "nvdac_aave_minus_blue_usdc_per_token": str(delta.quantize(Decimal("0.00000001"))),
            "nvdac_aave_minus_blue_bps": str((delta / blue * 10_000).quantize(Decimal("0.000001"))),
            "mag7_pooled_usdc_debt": selected["mag7_usdc_debt"],
            "base_level_1_queue_delay_s": selected["base_level_1_queue_delay_s"],
        }


def rpc(endpoint, method, params):
    request = Request(endpoint, data=json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    ).encode(), headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=15) as response:
        payload = json.load(response)
    if payload.get("id") != 1 or "error" in payload or payload.get("result") is None:
        raise ValueError(f"{method} unavailable from the pinned RPC origin: {payload.get('error')}")
    return payload["result"]


def checked_word(result, check):
    if not isinstance(result, str) or not re.fullmatch(r"0x(?:[0-9a-fA-F]{64})+", result):
        raise ValueError(f"Invalid ABI response for {check['label']}")
    offset = 2 + 64 * check["result_word"]
    word = result[offset:offset + 64]
    if len(word) != 64:
        raise ValueError(f"Missing ABI word for {check['label']}")
    value = int(word, 16)
    if sha256(str(value).encode("ascii")).hexdigest() != check["sha256_decimal_ascii"]:
        raise ValueError(f"Pinned response checksum differs for {check['label']}")
    return value


def fetch(manifest):
    origin, block = manifest["rpc_origin"], manifest["block"]
    observed_block = rpc(origin, "eth_getBlockByNumber", [block["number"], False])
    if any(observed_block[field] != block[field] for field in ("number", "hash", "timestamp")):
        raise ValueError("Pinned Base block differs")
    stamp = datetime.fromtimestamp(int(block["timestamp"], 16), timezone.utc)
    if stamp.date().isoformat() != manifest["observation_date_utc"]:
        raise ValueError("Pinned Base date differs")
    values = {}
    for call in manifest["calls"]:
        result = rpc(origin, "eth_call", [{"to": call["contract"], "data": call["calldata"]}, block["number"]])
        for check in call["checks"]:
            values[check["label"]] = checked_word(result, check)
    manager = {call["contract"] for call in manifest["calls"]
               if call["calldata"][:10] in ACCESS_MANAGER_SELECTORS}
    if "mag7_spoke_authority_raw" in values and (
            values["mag7_spoke_authority_raw"] != values["spoke_configurator_authority_raw"]
            or {int(address, 16) for address in manager} != {values["mag7_spoke_authority_raw"]}):
        raise ValueError("AccessManager views were not read from the Spoke and configurator authority")
    return {
        "rpc_origin": origin, "block": block, "observed_at_utc": stamp.isoformat(),
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "values": values,
    }


def compare_fetched(values, selected):
    """Require every fetched word to equal the published analysis value."""
    for label, series, exponent in PUBLISHED_FETCH_FIELDS:
        # Shift the published mantissa, preserving all digits of the Blue observation.
        with localcontext() as ctx:
            ctx.prec = 50
            expected = Decimal(selected[series]).scaleb(-exponent)
        if values[label] != expected:
            raise ValueError(f"Rebuilt input disagrees with published analysis for {label}")


def compare_private(analysis, report, debt, prices):
    groups = [{"venue": row["venue"], "chain": row["chain"], "under_1": row["below_1"],
               "from_1_under_100": row["below_100"] - row["below_1"], "at_least_100": row["at_least_100"]}
              for row in debt["groups"]]
    for field in ("confirmed_market_count", "priced_route_count", "control_counts", "route_cohorts"):
        if report[field] != prices[field]:
            raise ValueError(f"Private replay disagrees on {field}")
    tags = {row["name"]: set(row["controls"]) for row in analysis["cohorts"]}
    if any(set(route["control_classes"]) != tags[route["control_cohort"]] for route in prices["routes"]):
        raise ValueError("Private replay disagrees on a route control class")
    if Counter(route["control_cohort"] for route in prices["routes"]) != report["route_cohorts"]:
        raise ValueError("Private replay route rows disagree on route cohort counts")
    if groups != analysis["debt_bins"]:
        raise ValueError("Private replay disagrees on debt-size cohorts")
    if len(debt["markets"]) != report["confirmed_market_count"] or len(prices["routes"]) != report["priced_route_count"]:
        raise ValueError("Private replay disagrees on debt market or pricing route counts")
    cross_tab = debt_at_least_100_by_asset_and_stock_price_class(debt["markets"], prices["routes"])
    if cross_tab != report["debt_at_least_100_by_asset_and_stock_price_class"]:
        raise ValueError("Private replay disagrees on the debt cross-tab")
    aave, = (row for row in debt["markets"] if row["venue"] == "Aave V4")
    if aave["amounts"]["USDC"]["whole_loan_token_units"] != report["mag7_pooled_usdc_debt"]:
        raise ValueError("Private replay disagrees on MAG7 pooled USDC debt")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Check fixed Base views with keyless archive RPC")
    parser.add_argument("--status", action="store_true", help="List original-file availability and provenance")
    parser.add_argument("--compare-private", type=Path, nargs=2, metavar=("DEBT_JSON", "PRICING_JSON"),
                        help="Reconcile analytical aggregates with two locally replayed reports")
    args = parser.parse_args()
    analysis = read_json(EVIDENCE / "analysis.json")
    report = rebuild(analysis)
    if args.status:
        report["original_file_status"] = {
            name: {
                "exact_public_replay": "PROJECT_REBUILD_REQUIRES_PRIVATE_INPUTS" if name == "inventory.json"
                else "ORIGINAL_FILE_UNAVAILABLE",
                "accessed": entry["accessed"], "sha256": entry["sha256"],
                "origins": entry.get("urls", []),
            }
            for name, entry in read_json(EVIDENCE / "provenance.json").items()
        }
    if args.fetch:
        result = fetch(read_json(EVIDENCE / "public-fetch.json"))
        values = result["values"]
        selected = analysis["selected_findings"]
        compare_fetched(values, selected)
        report["verified_pinned_base_reads"] = result
    if args.compare_private:
        compare_private(analysis, report, *(read_json(path) for path in args.compare_private))
        report["private_debt_and_route_aggregates_match"] = True
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
