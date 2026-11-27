"""Exercise the Python fixture policy through actual unittest discovery."""

import os
from pathlib import Path
from shutil import copy2
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class HistoricalInputPolicyTests(unittest.TestCase):
    def test_absent_partial_and_corrupt_inputs_in_isolated_checkout(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            scripts = root / "scripts"
            scripts.mkdir()
            for name in ("count_markets.py", "historical_input_tests.py", "test_count_markets.py"):
                copy2(Path(__file__).with_name(name), scripts)
            fixtures = root / "data" / "evidence" / "2026-11-26"

            def run(strict):
                env = os.environ.copy()
                env.pop("REQUIRE_HISTORICAL_INPUTS", None)
                if strict:
                    env["REQUIRE_HISTORICAL_INPUTS"] = "1"
                return subprocess.run(
                    [sys.executable, "-m", "unittest", "discover", "-s", "scripts", "-v"],
                    cwd=root, env=env, capture_output=True, text=True, timeout=15,
                )

            default = run(strict=False)
            self.assertEqual(default.returncode, 0, default.stderr)
            self.assertIn("OK (skipped=3)", default.stderr)
            self.assertIn("skipped 'Missing ignored historical inputs directory'", default.stderr)
            strict = run(strict=True)
            self.assertNotEqual(strict.returncode, 0)
            self.assertIn(f"Missing ignored historical inputs directory: {fixtures}", strict.stderr)
            self.assertIn("evidence/README.md", strict.stderr)
            self.assertNotIn("skipped=", strict.stderr)

            fixtures.mkdir(parents=True)
            for corrupt in (False, True):
                if corrupt:
                    (fixtures / "issuer-identities.json").write_text("{")
                for strict_mode in (False, True):
                    with self.subTest(corrupt=corrupt, strict=strict_mode):
                        failed = run(strict=strict_mode)
                        self.assertNotEqual(failed.returncode, 0)
                        self.assertIn("JSONDecodeError" if corrupt else "issuer-identities.json.gz", failed.stderr)
                        self.assertNotIn("Missing ignored historical inputs directory", failed.stderr)
                        self.assertNotIn("skipped=", failed.stderr)
