"""Verify fixture-free analytical replay and archive response rejection."""

import unittest
from unittest.mock import patch

from rebuild_public import EVIDENCE, checked_word, fetch, read_json, rebuild


class PublicReplayTests(unittest.TestCase):
    def test_principal_results(self):
        report = rebuild(read_json(EVIDENCE / "analysis.json"))
        self.assertEqual((report["initial_market_count"], report["confirmed_market_count"],
                          report["priced_route_count"], report["keys_at_least_100_debt_units"]),
                         (23, 29, 45, 15))
        self.assertEqual((report["stock_quote_bound_or_gate"], report["absolute_pair_ratio_only"],
                          report["no_stock_quote_classified_bound_or_gate"], report["control_counts"]["unknown"]),
                         (15, 4, 25, 1))
        self.assertEqual(report["nvdac_computed_aave_usdc_per_token"], "151.54923372")
        self.assertEqual(report["nvdac_aave_minus_blue_bps"], "1.238253")

    def test_archive_checksum_and_result_shape(self):
        manifest = read_json(EVIDENCE / "public-fetch.json")
        call = manifest["calls"][-1]
        self.assertEqual(checked_word(f"0x{0:064x}{86400:064x}", call), 86400)
        with self.assertRaisesRegex(ValueError, "checksum differs"):
            checked_word(f"0x{0:064x}{86401:064x}", call)
        with self.assertRaisesRegex(ValueError, "Invalid ABI response"):
            checked_word("0x100", call)
        with self.assertRaisesRegex(ValueError, "Missing ABI word"):
            checked_word(f"0x{0:064x}", call)

    def test_fetch_stops_on_wrong_block(self):
        manifest = read_json(EVIDENCE / "public-fetch.json")
        with patch("rebuild_public.rpc", return_value={**manifest["block"], "hash": "0x00"}) as rpc:
            with self.assertRaisesRegex(ValueError, "Pinned Base block differs"):
                fetch(manifest)
            self.assertEqual(rpc.call_count, 1)
