"""Classify stock routes by the input that their observed control applies to."""

from collections import Counter


def classify(route):
    """Apply the evidence taxonomy in RESULTS to a priced, verified route."""
    pattern = route["pattern"]
    if pattern == "unresolved":
        return "unresolved", ("unknown",)
    if pattern == "aftermarket":
        return "base_aftermarket", ("stock_quote_acceptance",)
    if pattern == "selector":
        return "ethereum_selector", ("feed_selection", "issuer_multiplier")
    if pattern == "v2":
        if route["chain"] == 1:
            return "ethereum_direct", ("issuer_multiplier",)
        return "base_direct", ()
    if pattern == "midnight_v2":
        return "base_midnight", ()
    if pattern == "usd_cross_quote":
        return "aave_mag7", ("debt_quote_bound",)
    if pattern == "jupiter_equity_cache":
        return "jupiter_cache", ("absolute_pair_ratio",)
    if pattern == "pyth_equity_times_redemption_rate":
        return "kamino_opening_bell", ("stock_reserve_validation", "debt_quote_bound")
    if pattern == "chainlink_anchored_raydium_composite":
        return "kamino_strcx", ("stock_quote_anchor", "stock_reserve_validation", "scope_multiplier", "debt_quote_bound")
    if pattern == "klend_scope":
        if route["stock_scope_anchored"]:
            return "kamino_xstocks", ("stock_quote_anchor", "stock_reserve_validation", "scope_multiplier", "debt_quote_bound")
        return "kamino_backpack", ("stock_reserve_validation", "scope_multiplier", "debt_quote_bound")
    raise ValueError(f"Unclassified route pattern {pattern}")


def with_controls(report):
    cohorts = Counter()
    controls = Counter()
    for route in report["routes"]:
        cohort, tags = classify(route)
        cohorts[cohort] += 1
        controls.update(tags)
        route.update(control_cohort=cohort, control_classes=tags)
    return {**report, "route_cohorts": dict(sorted(cohorts.items())),
            "control_counts": dict(sorted(controls.items()))}
