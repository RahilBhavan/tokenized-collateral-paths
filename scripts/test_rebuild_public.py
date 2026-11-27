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
        check = next(check for call in manifest["calls"] for check in call["checks"]
                     if check["label"] == "base_level_1_queue_delay_s")
        self.assertEqual(checked_word(f"0x{0:064x}{86400:064x}", check), 86400)
        with self.assertRaisesRegex(ValueError, "checksum differs"):
            checked_word(f"0x{0:064x}{86401:064x}", check)
        with self.assertRaisesRegex(ValueError, "Invalid ABI response"):
            checked_word("0x100", check)
        with self.assertRaisesRegex(ValueError, "Missing ABI word"):
            checked_word(f"0x{0:064x}", check)

    def test_fetch_stops_on_wrong_block(self):
        manifest = read_json(EVIDENCE / "public-fetch.json")
        with patch("rebuild_public.rpc", return_value={**manifest["block"], "hash": "0x00"}) as rpc:
            with self.assertRaisesRegex(ValueError, "Pinned Base block differs"):
                fetch(manifest)
            self.assertEqual(rpc.call_count, 1)

    def test_fetch_checks_mag7_reserve_count_and_usdc_eligibility(self):
        manifest = read_json(EVIDENCE / "public-fetch.json")
        manifest["calls"] = [call for call in manifest["calls"]
                             if call["calldata"][:10] in ("0x99806546", "0x77778db3", "0xec17bb00")]
        usdc = 0x833589fcd6edb6e08f4c7c32d4f71b54bda02913
        tuples = [
            (9,),  # getReserveCount()
            (usdc, 1, 0, 6, 0, 0, 0),  # getReserve(7)
            (0, 10000, 0),  # getDynamicReserveConfig(7, 0)
        ]

        def responses(words):
            return [manifest["block"], *("0x" + "".join(f"{value:064x}" for value in row)
                                         for row in words)]

        with patch("rebuild_public.rpc", side_effect=responses(tuples)) as rpc:
            self.assertEqual(fetch(manifest)["values"], {
                "mag7_reserve_count": 9,
                "mag7_reserve_7_underlying_raw": usdc,
                "mag7_reserve_7_dynamic_config_key": 0,
                "mag7_reserve_7_key_0_collateral_factor_bps": 0,
            })
            data = [call.args[2][0]["data"] for call in rpc.call_args_list[1:]]
            self.assertEqual(data, ["0x99806546", f"0x77778db3{7:064x}", f"0xec17bb00{7:064x}{0:064x}"])

        for label, row, word in (
            ("mag7_reserve_count", 0, 0),
            ("mag7_reserve_7_underlying_raw", 1, 0),
            ("mag7_reserve_7_dynamic_config_key", 1, 6),
            ("mag7_reserve_7_key_0_collateral_factor_bps", 2, 0),
        ):
            with self.subTest(label=label):
                changed = [list(values) for values in tuples]
                changed[row][word] += 1
                with patch("rebuild_public.rpc", side_effect=responses(changed)):
                    with self.assertRaisesRegex(ValueError, f"Pinned response checksum differs for {label}$"):
                        fetch(manifest)
