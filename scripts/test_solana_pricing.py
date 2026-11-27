"""Check the read-only Solana reader against observed account and API outputs."""

import base64
from collections import Counter
from fractions import Fraction
import unittest
from unittest.mock import patch

from check_pricing import solana_rows
from route_controls import classify
from solana_pricing import EVIDENCE, FILE, Q60, chain_price, load, replay, routes


@unittest.skipUnless(
    EVIDENCE.exists() or EVIDENCE.is_symlink(),
    "Missing ignored historical inputs directory data/evidence/2026-11-26/",
)
class SolanaPricingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = replay(EVIDENCE)
        cls.kamino = cls.report["kamino"]
        cls.entries, = [book["entries"] for book in cls.kamino["scope_feeds"].values()]
        cls.vaults = {int(row["route_id"]): row for row in cls.report["jupiter"]}

    def reserve(self, pool_prefix, asset):
        for row in self.kamino["routes"]:
            if row["market_id"].startswith(pool_prefix):
                if row["collateral"] == asset:
                    return self.kamino["reserves"][row["route_id"]]
                if row["debt"] == asset:
                    return self.kamino["reserves"][row["debt_reserve"]]
        self.fail(f"No {asset} in {pool_prefix}")

    def test_replay_rejects_account_owner_size_discriminator_and_missing(self):
        key = self.kamino["routes"][0]["route_id"]
        for defect, error in (
            ("owner", "unexpected program owner"),
            ("size", "Unexpected Reserve layout"),
            ("discriminator", "Unexpected Reserve layout"),
            ("missing", "Missing account"),
        ):
            with self.subTest(defect=defect):
                saved = load(FILE, EVIDENCE)
                index = saved["request"]["params"][0].index(key)
                entries = saved["result"]["value"]
                entry = entries[index]
                if defect == "owner":
                    entry["owner"] = "11111111111111111111111111111111"
                elif defect == "missing":
                    entries[index] = None
                else:
                    data = base64.b64decode(entry["data"][0])
                    data = data[:-1] if defect == "size" else bytes([data[0] ^ 1]) + data[1:]
                    entry["data"][0] = base64.b64encode(data).decode()
                with patch("solana_pricing.load", side_effect=lambda name, directory:
                           saved if name == FILE else load(name, directory)):
                    with self.assertRaisesRegex(ValueError, error):
                        replay(EVIDENCE)

    def test_inventory_and_slots(self):
        self.assertEqual(self.report["inventory_slot"], 474271402)
        self.assertEqual(self.report["pricing_account_snapshot"]["slot"], 474280106)
        self.assertEqual(self.report["pricing_account_snapshot"]["clock_time"], 1795724481)
        self.assertEqual(Counter(row["venue"] for row in routes(EVIDENCE)),
                         {"Kamino": 11, "Jupiter Lend": 4})
        self.assertEqual(len(self.kamino["markets"]), 3)
        self.assertEqual(len(self.kamino["reserves"]), 14)
        self.assertEqual(set(self.vaults), {77, 80, 81, 84})
        for row in self.kamino["routes"]:
            self.assertTrue(self.kamino["reserves"][row["route_id"]]["scope_spot_matches_stored_sf"])

    def test_replayed_kamino_route_cohorts(self):
        expected = {"MU": "kamino_backpack", "AAPLx": "kamino_xstocks"}
        self.assertEqual(
            {row["collateral"]: classify(row)[0] for row in solana_rows(self.report)
             if row["venue"] == "Kamino" and row["collateral"] in expected},
            expected,
        )

    def test_xstocks_scope_clamps_to_adjusted_chainlink(self):
        for ticker, reference, index in (
            ("AAPLx", 258, 317), ("HOODx", 260, 320), ("CRCLx", 262, 323),
            ("GOOGLx", 264, 326), ("NVDAx", 268, 332), ("MSTRx", 270, 335),
            ("TSLAx", 272, 338),
        ):
            with self.subTest(ticker=ticker):
                reserve = self.reserve("5wJe", ticker)
                self.assertEqual(reserve["spot_chain"][0], index)
                clamp = self.entries[index]
                self.assertEqual((clamp["cap"], clamp["floor"]), (reference, reference))
                spot, _ = chain_price(reserve["spot_chain"], self.entries)
                ref = self.entries[reference]
                self.assertEqual(spot, Fraction(ref["value"], 10**ref["exponent"]))
                self.assertEqual(int(spot * Q60), reserve["stored_mark_sf"])
                self.assertEqual(ref["daily_auto_approval_bps"], 80)
        nvda = self.reserve("5wJe", "NVDAx")
        self.assertEqual(nvda["stored_mark_sf"], 172533723522511675722)
        self.assertEqual(nvda["native_assets_per_native_ctoken"], "1.000169763586")
        self.assertEqual(nvda["mint_info"]["scaled_ui"]["effective"], 1.001701196801074)
        self.assertEqual(self.reserve("8BNU", "NVDAx")["scope"], nvda["scope"])

    def test_backpack_multiplies_pyth_by_mint_factor(self):
        sndk = self.reserve("4iRH", "SNDK")
        self.assertEqual(self.entries[164]["sources"], [182, 181])
        self.assertEqual(self.entries[182]["feed_id"], 2858)
        scale = self.entries[181]
        self.assertEqual(scale["account"], sndk["mint"])
        self.assertEqual(scale["daily_auto_approval_bps"], 2)
        self.assertAlmostEqual(scale["value"] / 10**scale["exponent"],
                               sndk["mint_info"]["scaled_ui"]["effective"], places=13)
        self.assertEqual(sndk["stored_usd_per_token"], "613.403070257980")
        self.assertEqual(sndk["stored_mark_age_s"], 69682)

    def test_kamino_debt_has_independent_marks(self):
        for prefix, asset, stored, spot, cap in (
            ("4iRH", "USDC", "0.999867600000", "0.999850120000", 3_000_000 * 10**6),
            ("5wJe", "USDC", "0.999850120000", "0.999850120000", 16_000_000 * 10**6),
            ("8BNU", "PYUSD", "0.999972780000", "0.999603550000", 32_000_000 * 10**6),
        ):
            with self.subTest(pool=prefix):
                reserve = self.reserve(prefix, asset)
                self.assertEqual(reserve["stored_usd_per_token"], stored)
                self.assertEqual(reserve["scope_usd_per_token"], spot)
                self.assertEqual(reserve["borrow_limit_native"], cap)
                clamped = self.entries[reserve["spot_chain"][0]]
                self.assertEqual((clamped["cap"], clamped["floor"]), (12, 189))

    def test_jupiter_cache_api_and_accounting_rates(self):
        for vault_id, raw, debt, accounting_quote in (
            (77, 382809000000000000000, "USDC", 373602064916774782),
            (80, 151832858905122791550, "USDC", 148238210501838096),
            (81, 382809000000000000000, "JupUSD", 373993506886260552),
            (84, 151832858905122791550, "JupUSD", 148393373052238975),
        ):
            with self.subTest(vault=vault_id):
                row = self.vaults[vault_id]
                self.assertEqual(row["cache"]["price_raw"], raw)
                self.assertEqual(row["cache_quote_1e15"], raw // 1000)
                self.assertTrue(row["api_operate_matches_cache"])
                self.assertTrue(row["api_liquidate_matches_cache"])
                self.assertEqual(row["factor_per_mille"], 650)
                self.assertEqual(row["debt"], debt)
                self.assertEqual(row["debt_mint_info"]["decimals"], 6)
                self.assertEqual(row["vault_state"]["quote_using_cached_exchange_rates_1e15"],
                                 accounting_quote)
        self.assertEqual(self.vaults[80]["sources"], self.vaults[84]["sources"])
        self.assertEqual(self.vaults[77]["sources"], self.vaults[81]["sources"])
        self.assertEqual(self.vaults[80]["cache"]["last_multiplier_raw"], 1001701196801074000)
        self.assertEqual(self.vaults[80]["cache"]["feeds"][0]["id"],
                         self.entries[268]["feed_id_hex"])


if __name__ == "__main__":
    unittest.main()
