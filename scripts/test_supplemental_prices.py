import base64
import unittest
from unittest.mock import patch

from check_pricing import coverage, solana_rows
from solana_pricing import CLOCK
from solana_supplemental import EVIDENCE, FILE, cohort, load, replay


@unittest.skipUnless(
    EVIDENCE.exists() or EVIDENCE.is_symlink(),
    "Missing ignored historical inputs directory data/evidence/2026-11-26/",
)
class SupplementalSolanaPricingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = replay(EVIDENCE)
        cls.kamino = cls.report["kamino"]
        cls.routes = {row["collateral"]: row for row in cls.kamino["routes"]}
        cls.entries, = [book["entries"] for book in cls.kamino["scope_feeds"].values()]

    def test_replay_rejects_corrupt_reserve_owner(self):
        saved = load(FILE, EVIDENCE)
        index = saved["request"]["params"][0].index(self.routes["STRCx"]["route_id"])
        saved["result"]["value"][index]["owner"] = "11111111111111111111111111111111"
        with patch("solana_supplemental.load", side_effect=lambda name, directory:
                   saved if name == FILE else load(name, directory)):
            with self.assertRaisesRegex(ValueError, "unexpected program owner"):
                replay(EVIDENCE)

    def test_replay_rejects_slot_before_eligibility(self):
        saved = load(FILE, EVIDENCE)
        early_slot = 474282784
        saved["result"]["context"]["slot"] = early_slot
        saved["blockTime"]["request"]["params"] = [early_slot]
        index = saved["request"]["params"][0].index(CLOCK)
        clock = saved["result"]["value"][index]
        data = base64.b64decode(clock["data"][0])
        clock["data"][0] = base64.b64encode(early_slot.to_bytes(8, "little") + data[8:]).decode()
        with patch("solana_supplemental.load", side_effect=lambda name, directory:
                   saved if name == FILE else load(name, directory)):
            with self.assertRaisesRegex(ValueError, "slot predates the eligibility pins"):
                replay(EVIDENCE)

    def test_opening_bell_replays_redemption_rate_and_equity_legs(self):
        for symbol, rate_id, equity_id, scope, stored in (
            ("FWDI", 2988, 2948, "3.415000000000", "3.384990000000"),
            ("GLXY", 2329, 2288, "12.050000000000", "21.045020000000"),
        ):
            with self.subTest(symbol=symbol):
                row = self.routes[symbol]
                price = row["price_path"]
                self.assertEqual(price["equity_feed"]["pyth_lazer_id"], equity_id)
                self.assertEqual(price["redemption_rate_feed"]["pyth_lazer_id"], rate_id)
                self.assertEqual(price["scope_product_from_cached_legs"], scope)
                self.assertTrue(price["product_matches_scope"])
                reserve = self.kamino["reserves"][row["route_id"]]
                self.assertEqual(reserve["stored_usd_per_token"], stored)
                self.assertFalse(reserve["scope_spot_matches_stored_sf"])
                self.assertGreater(reserve["scope_spot_age_s"], reserve["max_spot_age_s"])
                self.assertTrue(row["debt_reserve"].startswith("BnYNV"))
                self.assertEqual(reserve["native_assets_per_native_ctoken"], "1.000000000000")

    def test_strcx_prices_the_clamp_and_raydium_direction(self):
        row = self.routes["STRCx"]
        price = row["price_path"]
        reserve = self.kamino["reserves"][row["route_id"]]
        self.assertEqual(self.entries[394]["cap"], self.entries[394]["floor"])
        self.assertEqual(self.entries[393]["sources"], [302, 391])
        self.assertEqual(price["anchor_usd_per_token"], "108.609373178363")
        self.assertEqual(price["raydium"]["pool_state_quote"], "108.629174999706")
        self.assertEqual(price["raydium"]["pool_state_quote"], price["raydium"]["cached_scope_quote"])
        self.assertTrue(price["raydium"]["pool_state_matches_scope"])
        self.assertTrue(price["scope_spot_matches_anchor"])
        self.assertTrue(reserve["scope_spot_matches_stored_sf"])
        self.assertEqual(reserve["mint_info"]["scaled_ui"]["effective"], 1.1080327808443446)
        self.assertEqual(row["stored_debt_per_collateral_before_factors"], "108.620377508808")

    def test_coverage_checks_routes_even_when_market_count_would_match(self):
        expected, _, _ = cohort(EVIDENCE)
        rows = list(solana_rows(self.report))
        counted = coverage(expected, rows)
        self.assertEqual(self.report["pricing_account_snapshot"]["slot"], 474287774)
        self.assertEqual(counted["confirmed_market_count"], 2)
        self.assertEqual(counted["priced_route_count"], 3)
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            coverage(expected, rows[1:])
        with self.assertRaisesRegex(ValueError, "Duplicate pricing route"):
            coverage(expected, [*rows, rows[0]])
