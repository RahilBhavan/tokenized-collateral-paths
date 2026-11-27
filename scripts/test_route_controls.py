"""Check the classification of each observed collateral-price path."""

import unittest

from route_controls import classify


class RouteControlTests(unittest.TestCase):
    def test_known_patterns(self):
        cases = (
            ({"pattern": "unresolved"}, "unresolved", ("unknown",)),
            ({"pattern": "aftermarket"}, "base_aftermarket", ("stock_quote_acceptance",)),
            ({"pattern": "selector"}, "ethereum_selector", ("feed_selection", "issuer_multiplier")),
            ({"pattern": "v2", "chain": 1}, "ethereum_direct", ("issuer_multiplier",)),
            ({"pattern": "v2", "chain": 8453}, "base_direct", ()),
            ({"pattern": "midnight_v2"}, "base_midnight", ()),
            ({"pattern": "usd_cross_quote"}, "aave_mag7", ("debt_quote_bound",)),
            ({"pattern": "jupiter_equity_cache"}, "jupiter_cache", ("absolute_pair_ratio",)),
            ({"pattern": "pyth_equity_times_redemption_rate"}, "kamino_opening_bell",
             ("stock_reserve_validation", "debt_quote_bound")),
            ({"pattern": "chainlink_anchored_raydium_composite"}, "kamino_strcx",
             ("stock_quote_anchor", "stock_reserve_validation", "scope_multiplier", "debt_quote_bound")),
            ({"pattern": "klend_scope", "stock_scope_anchored": True}, "kamino_xstocks",
             ("stock_quote_anchor", "stock_reserve_validation", "scope_multiplier", "debt_quote_bound")),
            ({"pattern": "klend_scope", "stock_scope_anchored": False}, "kamino_backpack",
             ("stock_reserve_validation", "scope_multiplier", "debt_quote_bound")),
        )
        for route, cohort, tags in cases:
            with self.subTest(route=route):
                self.assertEqual(classify(route), (cohort, tags))

    def test_unknown_pattern_is_rejected(self):
        with self.assertRaisesRegex(ValueError, r"^Unclassified route pattern unexpected$"):
            classify({"pattern": "unexpected"})
