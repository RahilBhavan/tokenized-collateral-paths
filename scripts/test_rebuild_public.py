"""Verify fixture-free analytical replay and archive response rejection."""

from decimal import Decimal
import io
import unittest
from unittest.mock import patch

from check_coverage import AAVE_DEBT, BLUE_DEBT, KAMINO_DEBT
from rebuild_public import (
    ACCESS_MANAGER_SELECTORS, EVIDENCE, PUBLISHED_FETCH_FIELDS, checked_word, compare_fetched, compare_private,
    debt_at_least_100_by_asset_and_stock_price_class, fetch, main, read_json, rebuild, rpc,
)


def amount(raw, basis=BLUE_DEBT, decimals=6):
    return {"raw": raw, "decimals": decimals, "basis": basis}


def blue_market(deployment, **amounts):
    return {"venue": "Morpho Blue", "chain": 8453, "deployment": deployment,
            "market_id": "0xab", "amounts": amounts}


def route(market, asset, *classes, collateral="stock"):
    return {"venue": market["venue"], "chain": market["chain"], "market_id": market["market_id"],
            "route_id": market["deployment"] or collateral, "collateral": collateral, "debt": asset,
            "control_classes": classes}


class DebtCrossTabTests(unittest.TestCase):
    def test_canonical_keys_and_exact_floor(self):
        first = blue_market("0x12", USDC=amount(100_000_000))
        second = blue_market("0x34", USDC=amount(99_999_999))
        first_route = {**route(first, "USDC"), "market_id": "0xAB"}
        self.assertEqual(debt_at_least_100_by_asset_and_stock_price_class(
            [first, second], [first_route, route(second, "USDC", "unknown")]), [
            {"loan_assets": ["USDC"], "stock_price_classes": ["pass_through"],
             "market_keys": 1, "pooled_keys": 0},
        ])

    def test_multi_asset_and_class_pool_gets_one_cell(self):
        pool = {"venue": "Kamino", "chain": "solana", "deployment": "", "market_id": "Pool",
                "amounts": {"USDC": amount(100_000_000, KAMINO_DEBT),
                            "PYUSD": amount(10_000, KAMINO_DEBT, decimals=2),
                            "OTHER": amount(9_999, KAMINO_DEBT, decimals=2)}}
        routes = [route(pool, "USDC/PYUSD", "stock_reserve_validation"),
                  route(pool, "USDC", "debt_quote_bound", collateral="other-stock"),
                  route(pool, "OTHER", "unknown")]
        self.assertEqual(debt_at_least_100_by_asset_and_stock_price_class([pool], routes), [
            {"loan_assets": ["PYUSD", "USDC"], "stock_price_classes": ["pass_through", "stock_price_rule"],
             "market_keys": 1, "pooled_keys": 1},
        ])
        with self.assertRaisesRegex(ValueError, "Duplicate pricing route"):
            debt_at_least_100_by_asset_and_stock_price_class([pool], [
                *routes, {**routes[0], "debt": "PYUSD/USDC"},
            ])
        # The amounts now sum to over 100 only if unlike tokens are added.
        pool["amounts"]["USDC"]["raw"] -= 1
        pool["amounts"]["PYUSD"]["raw"] -= 1
        self.assertEqual(debt_at_least_100_by_asset_and_stock_price_class([pool], routes), [])

    def test_rejects_incomplete_join_and_invalid_amount(self):
        market = blue_market("0x12", USDC=amount(100_000_000))
        priced = route(market, "USDC")
        for markets, routes, message in (
            ([market, market], [priced], "Duplicate debt market"),
            ([market], [priced, {**priced, "market_id": "0xAB"}], "Duplicate pricing route"),
            ([market], [route(market, "USDT")], "assets or market keys differ"),
            ([market], [route(market, "USDC/USDC")], "Invalid pricing route loan assets"),
            ([market], [], "assets or market keys differ"),
            ([], [priced], "market keys differ"),
            ([blue_market("0x12", USDC=amount(-1))], [priced], "Invalid debt amount"),
        ):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                debt_at_least_100_by_asset_and_stock_price_class(markets, routes)

    def test_private_comparison_rejects_table_with_right_total_and_wrong_cell(self):
        market = {"venue": "Aave V4", "chain": 8453, "deployment": "", "market_id": "0xab",
                  "amounts": {"USDC": {**amount(100_000_000, AAVE_DEBT), "whole_loan_token_units": "100"}}}
        priced = {**route(market, "USDC", "debt_quote_bound"), "control_cohort": "aave"}
        groups = [{"venue": "Aave V4", "chain": 8453, "below_1": 0, "below_100": 0, "at_least_100": 1}]
        analysis = {
            "debt_bins": [{"venue": "Aave V4", "chain": 8453, "under_1": 0,
                           "from_1_under_100": 0, "at_least_100": 1}],
            "cohorts": [{"name": "aave", "controls": ["debt_quote_bound"]}],
        }
        counts = {"confirmed_market_count": 1, "priced_route_count": 1,
                  "control_counts": {"debt_quote_bound": 1}, "route_cohorts": {"aave": 1}}
        cell = {"loan_assets": ["USDC"], "stock_price_classes": ["pass_through"],
                "market_keys": 1, "pooled_keys": 1}
        report = {**counts, "mag7_pooled_usdc_debt": "100",
                  "debt_at_least_100_by_asset_and_stock_price_class": [cell]}
        debt, prices = {"markets": [market], "groups": groups}, {**counts, "routes": [priced]}
        compare_private(analysis, report, debt, prices)
        cell["pooled_keys"] = 0
        with self.assertRaisesRegex(ValueError, "disagrees on the debt cross-tab"):
            compare_private(analysis, report, debt, prices)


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
        cross_tab = report["debt_at_least_100_by_asset_and_stock_price_class"]
        self.assertEqual(sum(cell["market_keys"] for cell in cross_tab), 15)
        self.assertEqual(sum(cell["pooled_keys"] for cell in cross_tab), 6)
        self.assertEqual({(tuple(cell["loan_assets"]), tuple(cell["stock_price_classes"])):
                          cell["market_keys"] for cell in cross_tab}, {
            (("JupUSD",), ("pair_ratio_only",)): 2,
            (("PYUSD",), ("stock_price_rule",)): 1,
            (("USDC",), ("pair_ratio_only",)): 2,
            (("USDC",), ("pass_through",)): 6,
            (("USDC",), ("stock_price_rule",)): 4,
        })

    def test_published_cross_tab_requires_unique_cells_and_matching_total(self):
        analysis = read_json(EVIDENCE / "analysis.json")
        cross_tab = analysis["debt_at_least_100_by_asset_and_stock_price_class"]
        cross_tab[0]["market_keys"] += 1
        with self.assertRaisesRegex(ValueError, "must reconcile"):
            rebuild(analysis)
        cross_tab[0]["market_keys"] -= 1
        cross_tab.append(cross_tab[0])
        with self.assertRaisesRegex(ValueError, "Invalid published debt cross-tab cell"):
            rebuild(analysis)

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
        with patch("rebuild_public.rpc", return_value={**manifest["block"], "hash": "0x00"}) as rpc_mock:
            with self.assertRaisesRegex(ValueError, "Pinned Base block differs"):
                fetch(manifest)
            self.assertEqual(rpc_mock.call_count, 1)

    def test_fetch_stops_on_wrong_utc_date(self):
        manifest = read_json(EVIDENCE / "public-fetch.json")
        shifted_timestamp = hex(int(manifest["block"]["timestamp"], 16) + 86_400)
        manifest["block"] = {**manifest["block"], "timestamp": shifted_timestamp}
        with patch("rebuild_public.rpc", return_value=manifest["block"]) as rpc_mock:
            with self.assertRaisesRegex(ValueError, "Pinned Base date differs"):
                fetch(manifest)
            self.assertEqual(rpc_mock.call_count, 1)

    def test_rpc_rejects_payload_carrying_both_error_and_result(self):
        body = io.BytesIO(b'{"jsonrpc":"2.0","id":1,"error":{"code":-32000,"message":"fail"},"result":"0x1"}')
        with patch("rebuild_public.urlopen") as mock_open:
            mock_open.return_value.__enter__.return_value = body
            with self.assertRaisesRegex(ValueError, "unavailable from the pinned RPC origin"):
                rpc("https://example.invalid", "eth_call", [])

    def test_rebuild_counts_morpho_midnight_under_one_loan_unit(self):
        analysis = read_json(EVIDENCE / "analysis.json")
        midnight, = (row for row in analysis["debt_bins"] if row["venue"] == "Morpho Midnight")
        self.assertGreater(midnight["from_1_under_100"], 0)
        midnight["from_1_under_100"] -= 1
        midnight["under_1"] += 1
        report = rebuild(analysis)
        self.assertEqual(report["morpho_keys_below_one_loan_unit"], 9)

    def test_fetch_reads_access_manager_delays_from_the_spoke_authority(self):
        manifest = read_json(EVIDENCE / "public-fetch.json")
        manager = 0x4010c94698ede9d895814502b6eb122d764a1cc6
        manifest["calls"] = [call for call in manifest["calls"]
                             if call["calldata"][:10] in ("0xbf7e214f", *ACCESS_MANAGER_SELECTORS)]
        self.assertEqual(len(manifest["calls"]), 7)
        configurator = "0x0191b1aa743c6b3c545119b5d56a0577d7f3a57f"[2:].zfill(64)

        def responses(words):
            return [manifest["block"], *(f"0x{value:064x}" for value in words)]

        with patch("rebuild_public.rpc", side_effect=responses((manager, manager, 0, 0, 0, 400, 0))) as rpc:
            values = fetch(manifest)["values"]
            data = [call.args[2][0]["data"] for call in rpc.call_args_list[1:]]
        self.assertEqual(values["access_manager_configurator_target_admin_delay_s"], 0)
        self.assertEqual(values["access_manager_configurator_target_closed"], 0)
        self.assertEqual(values["access_manager_role_400_grant_delay_s"], 0)
        self.assertEqual(values["access_manager_price_source_selector_role"], 400)
        self.assertEqual(values["access_manager_role_400_admin_role"], 0)
        self.assertEqual(data, ["0xbf7e214f", "0xbf7e214f", "0x4c1da1e2" + configurator,
                                "0xa166aa89" + configurator, f"0x12be8727{400:064x}",
                                "0x6d5115bd" + configurator + "7f1e3675" + "0" * 56, f"0x530dd456{400:064x}"])
        for label, row, value in (
            ("access_manager_configurator_target_admin_delay_s", 2, 1),
            ("access_manager_configurator_target_closed", 3, 1),
            ("access_manager_role_400_grant_delay_s", 4, 3600),
            ("access_manager_price_source_selector_role", 5, 401),
            ("access_manager_role_400_admin_role", 6, 1),
        ):
            with self.subTest(label=label):
                changed = [manager, manager, 0, 0, 0, 400, 0]
                changed[row] = value
                with patch("rebuild_public.rpc", side_effect=responses(changed)):
                    with self.assertRaisesRegex(ValueError, f"Pinned response checksum differs for {label}$"):
                        fetch(manifest)
        other = manager + 1
        with patch("rebuild_public.rpc", side_effect=responses((manager, other, 0, 0, 0, 400, 0))):
            with self.assertRaisesRegex(ValueError, "differs for spoke_configurator_authority_raw$"):
                fetch(manifest)

    def test_fetch_rejects_access_manager_views_read_from_another_contract(self):
        manifest = read_json(EVIDENCE / "public-fetch.json")
        manager = 0x4010c94698ede9d895814502b6eb122d764a1cc6
        manifest["calls"] = [call for call in manifest["calls"]
                             if call["calldata"][:10] in ("0xbf7e214f", *ACCESS_MANAGER_SELECTORS)]
        words = (manager, manager, 0, 0, 0, 400, 0)
        # Each view must come from the authority the Spoke and configurator name.
        for selector in ACCESS_MANAGER_SELECTORS:
            with self.subTest(selector=selector):
                swapped = read_json(EVIDENCE / "public-fetch.json")
                swapped["calls"] = [dict(call) for call in manifest["calls"]]
                call, = [call for call in swapped["calls"] if call["calldata"][:10] == selector]
                call["contract"] = "0x" + f"{manager + 1:040x}"
                with patch("rebuild_public.rpc", side_effect=[swapped["block"],
                                                              *(f"0x{value:064x}" for value in words)]):
                    with self.assertRaisesRegex(ValueError, "AccessManager views were not read from the Spoke"):
                        fetch(swapped)

    def test_every_published_fetch_field_is_compared_with_the_analysis(self):
        analysis = read_json(EVIDENCE / "analysis.json")["selected_findings"]
        self.assertEqual({label for label, _, _ in PUBLISHED_FETCH_FIELDS}, {
            "base_blue_price_raw", "mag7_nvdac_price_raw", "mag7_usdc_price_raw", "mag7_usdc_debt_raw",
            "base_level_1_queue_delay_s", "access_manager_configurator_target_admin_delay_s",
            "access_manager_configurator_target_closed", "access_manager_role_400_grant_delay_s",
            "access_manager_price_source_selector_role", "access_manager_role_400_admin_role"})
        values = {
            "base_blue_price_raw": 1515304704100000000000000000000000000, "mag7_nvdac_price_raw": 15153047041,
            "mag7_usdc_price_raw": 99987619, "mag7_usdc_debt_raw": 8272284261566,
            "base_level_1_queue_delay_s": 86400, "access_manager_configurator_target_admin_delay_s": 0,
            "access_manager_configurator_target_closed": 0, "access_manager_role_400_grant_delay_s": 0,
            "access_manager_price_source_selector_role": 400, "access_manager_role_400_admin_role": 0,
        }
        compare_fetched(values, analysis)
        for label in values:
            with self.subTest(label=label):
                with self.assertRaisesRegex(ValueError, f"published analysis for {label}$"):
                    compare_fetched({**values, label: values[label] + 1}, analysis)

    def test_main_fetch_rejects_a_pinned_read_that_differs_from_the_analysis(self):
        analysis = read_json(EVIDENCE / "analysis.json")["selected_findings"]
        values = {label: int(Decimal(analysis[series]).scaleb(-exponent))
                  for label, series, exponent in PUBLISHED_FETCH_FIELDS}
        with patch("sys.argv", ["rebuild_public.py", "--fetch"]), \
                patch("rebuild_public.fetch", return_value={"values": values}), \
                patch("sys.stdout", new_callable=io.StringIO) as out:
            main()
            self.assertIn("verified_pinned_base_reads", out.getvalue())
        values["access_manager_configurator_target_closed"] = 1
        with patch("sys.argv", ["rebuild_public.py", "--fetch"]), \
                patch("rebuild_public.fetch", return_value={"values": values}):
            with self.assertRaisesRegex(ValueError, "access_manager_configurator_target_closed"):
                main()

    def test_published_cross_tab_rejects_a_zero_count_cell(self):
        analysis = read_json(EVIDENCE / "analysis.json")
        cross_tab = analysis["debt_at_least_100_by_asset_and_stock_price_class"]
        cross_tab.append({"loan_assets": ["ZZZ"], "stock_price_classes": ["pass_through"],
                          "market_keys": 0, "pooled_keys": 0})
        with self.assertRaisesRegex(ValueError, "Invalid published debt cross-tab cell"):
            rebuild(analysis)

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
