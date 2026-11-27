import unittest
from collections import Counter

from count_markets import EVIDENCE, evidence_row, inventory, market_key, summarize


@unittest.skipUnless(
    EVIDENCE.exists() or EVIDENCE.is_symlink(),
    "Missing ignored historical inputs directory data/evidence/2026-11-26/",
)
class InventoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = inventory(EVIDENCE)

    def test_count_by_venue(self):
        result = summarize(self.rows)
        self.assertEqual(result["verified_lower_bound"], 23)
        self.assertEqual(result["by_chain_and_venue"], {
            "1 Morpho Blue": 4,
            "8453 Aave V4": 1,
            "8453 Morpho Blue": 11,
            "solana Jupiter Lend": 4,
            "solana Kamino": 3,
        })
        self.assertEqual(result["decision"], "continue_broader_coverage")

    def test_pooled_collaterals_and_isolated_vaults(self):
        verified = [row for row in self.rows if row["status"] == "verified"]
        aave = [row for row in verified if row["venue"] == "Aave V4"]
        self.assertEqual(len(aave), 8)
        self.assertEqual(len({market_key(row) for row in aave}), 1)
        self.assertIn("SPCXc", {row["collateral"] for row in aave})
        kamino = [row for row in verified if row["venue"] == "Kamino"]
        self.assertEqual(sorted(Counter(map(market_key, kamino)).values()), [1, 3, 7])
        jupiter = [row for row in verified if row["venue"] == "Jupiter Lend"]
        self.assertEqual(len({market_key(row) for row in jupiter}), 4)
        self.assertEqual({row["collateral"] for row in jupiter}, {"TSLAx", "NVDAx"})

    def test_limits_and_exclusions(self):
        status = {(row["venue"], row["collateral"]): row["status"] for row in self.rows}
        self.assertEqual(status["Kamino", "METAx"], "collateral_disabled")
        self.assertEqual(status["Kamino", "SPCX"], "elevation_route_unverified")
        self.assertEqual(status["Euler", "TSLAon"], "collateral_disabled")
        self.assertEqual(status["Jupiter Lend", "SPYx"], "fund_excluded")
        self.assertEqual(status["Aave V3", "AAPLc"], "not_listed")
        self.assertEqual(status["Aave V4", "MSTRc"], "not_listed")
        morpho = [row for row in self.rows if row["venue"] == "Morpho Blue"]
        for outcome in ("identity_unknown", "loan_only", "unfunded", "no_outstanding_debt"):
            self.assertIn(outcome, {row["status"] for row in morpho})


class InventoryLogicTest(unittest.TestCase):
    def test_threshold_ignores_duplicate_and_unknown_rows(self):
        rows = [
            evidence_row("Aave V4", 8453, f"0x{i:040x}", "AAPLc", "USDC", "verified", "")
            for i in range(4)
        ]
        duplicate = {**rows[0], "collateral": "NVDAc"}
        unknown = {**rows[0], "market_id": "0xabc", "status": "eligibility_unknown"}
        self.assertEqual(summarize(rows + [duplicate, unknown])["decision"], "inconclusive")
        self.assertEqual(summarize(rows + [{**unknown, "status": "verified"}])["decision"],
                         "continue_broader_coverage")

    def test_morpho_keys_include_chain_and_deployment(self):
        row = evidence_row("Morpho Blue", 1, "0xABC", "TSLAon", "USDC", "verified", "", "0xdef")
        self.assertEqual(market_key(row), market_key({**row, "market_id": "0xabc", "route_id": "0xDEF"}))
        self.assertNotEqual(market_key(row), market_key({**row, "chain": 8453}))
        self.assertNotEqual(market_key(row), market_key({**row, "route_id": "0xaaa"}))


if __name__ == "__main__":
    unittest.main()
