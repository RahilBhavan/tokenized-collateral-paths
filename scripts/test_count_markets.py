from collections import Counter
import unittest

from count_markets import EVIDENCE, evidence_row, inventory, kamino_debt_is_active, market_key, summarize
from historical_input_tests import historical_inputs


@historical_inputs(EVIDENCE)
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


class KaminoDebtActivityTest(unittest.TestCase):
    """Synthetic accounts: the debt counter is a 60-bit fixed-point value compared with the borrow limit."""

    @staticmethod
    def accounts(debt_raw=5 << 60, limit=6, flag=None, enabled=1):
        market, reserve = bytearray(4664), bytearray(8624)
        reserve[232:248] = debt_raw.to_bytes(16, "little")
        reserve[5024:5032] = limit.to_bytes(8, "little")
        reserve[224:232] = enabled.to_bytes(8, "little")
        if flag:
            target, offset, size = flag
            (market if target == "market" else reserve)[offset:offset + size] = (1).to_bytes(size, "little")
        return bytes(market), bytes(reserve)

    def test_debt_below_the_limit_is_active_only_when_positive_and_enabled(self):
        self.assertTrue(kamino_debt_is_active(*self.accounts()))
        self.assertFalse(kamino_debt_is_active(*self.accounts(limit=5)))
        self.assertFalse(kamino_debt_is_active(*self.accounts(debt_raw=0)))
        self.assertFalse(kamino_debt_is_active(*self.accounts(enabled=0)))

    def test_fractional_debt_does_not_count_toward_the_limit(self):
        # 5.5 units shifts to 5, still below a limit of 6. A shift of 59 would read 11.
        self.assertTrue(kamino_debt_is_active(*self.accounts(debt_raw=(5 << 60) + (1 << 59))))
        self.assertFalse(kamino_debt_is_active(*self.accounts(debt_raw=(1 << 60) - 1, limit=1)))
        self.assertTrue(kamino_debt_is_active(*self.accounts(debt_raw=1 << 60, limit=2)))

    def test_any_borrow_restriction_flag_disables_the_debt(self):
        for flag in (("market", 122, 1), ("market", 124, 1), ("reserve", 4856, 1), ("reserve", 4864, 1)):
            with self.subTest(flag=flag):
                self.assertFalse(kamino_debt_is_active(*self.accounts(flag=flag)))


if __name__ == "__main__":
    unittest.main()
