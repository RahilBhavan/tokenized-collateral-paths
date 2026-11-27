"""Check the amount bases, exact threshold behavior and decimal evidence."""

from copy import deepcopy
import unittest

from check_coverage import (
    BLUE_DEBT, EVIDENCE, STABLECOINS, debt_size, evm_loan_decimals, inventory, load,
    morpho_extension, summarize_debt, supplemental_routes,
)
from count_markets import evidence_row


class DebtLogicTests(unittest.TestCase):
    def test_thresholds_are_strict_and_in_token_units(self):
        amounts = (999_999, 1_000_000, 99_999_999, 100_000_000)
        rows = [evidence_row("Morpho Blue", 8453, str(i), "NVDAc", "USDC", "verified", "test")
                for i in range(len(amounts))]
        report = summarize_debt((row, "USDC", amount, 6, BLUE_DEBT, 1)
                                for row, amount in zip(rows, amounts, strict=True))
        self.assertEqual((report["below_1"], report["below_100"], report["at_least_100"]), (1, 3, 1))

    def test_duplicate_or_unrecognized_morpho_asset_rejected(self):
        row = evidence_row("Morpho Blue", 8453, "market", "NVDAc", "USDC", "verified", "test")
        item = (row, "USDC", 1, 6, BLUE_DEBT, 1)
        with self.assertRaisesRegex(ValueError, "Duplicate debt"):
            summarize_debt([item, item])
        with self.assertRaisesRegex(ValueError, "Unexpected debt"):
            summarize_debt([({**row, "debt": "PYUSD"}, "PYUSD", 1, 6, BLUE_DEBT, 1)])


@unittest.skipUnless(
    EVIDENCE.exists() or EVIDENCE.is_symlink(),
    "Missing ignored historical inputs directory data/evidence/2026-11-26/",
)
class DebtEvidenceTests(unittest.TestCase):
    def test_pinned_loan_decimals_and_rejection(self):
        for (chain, symbol), token in STABLECOINS.items():
            with self.subTest(chain=chain, symbol=symbol):
                saved = load("evm-pricing-rpc", EVIDENCE)["chains"][str(chain)]
                anchor = load("morpho-rpc", EVIDENCE)["anchors"][str(chain)]
                self.assertEqual(evm_loan_decimals(chain, symbol, token, anchor, [saved]), 6)
                bad = deepcopy(saved)
                bad["calls"][token + "/0x313ce567"]["result"] = f"0x{18:064x}"
                with self.assertRaisesRegex(ValueError, "Expected six"):
                    evm_loan_decimals(chain, symbol, token, anchor, [bad])
                with self.assertRaisesRegex(ValueError, "Missing pinned decimals"):
                    evm_loan_decimals(chain, symbol, token, {**anchor, "number": "0x1"}, [saved])

    def test_all_venues_counts_and_loan_unit_sums(self):
        strcon, _ = morpho_extension()
        report = debt_size(inventory(EVIDENCE), strcon, supplemental_routes(strcon))
        self.assertEqual((report["keys"], report["below_1"], report["below_100"], report["at_least_100"]),
                         (29, 8, 14, 15))
        self.assertEqual([(r["venue"], r["chain"], r["keys"], r["at_least_100"]) for r in report["groups"]],
                         [("Aave V4", 8453, 1, 1), ("Jupiter Lend", "solana", 4, 4),
                          ("Kamino", "solana", 5, 5), ("Morpho Blue", 1, 5, 0),
                          ("Morpho Blue", 8453, 11, 5), ("Morpho Midnight", 8453, 3, 0)])
        self.assertEqual([r["whole_loan_token_units"] for r in report["asset_totals"]],
                         ["8272284.261566", "179756.123519", "569828.295687",
                          "3358631.589901", "9814399.242065", "97.155265",
                          "1.842244", "14559.294979", "49.719382"])
