"""Unit tests for standalone CoreCompass (zero floats, zero magic numbers, autonomous monotone halting)."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from corecompass import CoreCompass, delta_bit, density_ge


class TestCoreCompass(unittest.TestCase):
    def test_zero_float_bit_algebra(self) -> None:
        self.assertIsInstance(delta_bit(16, 2), int)
        self.assertEqual(delta_bit(16, 2), 3)
        self.assertTrue(density_ge(10, 8, 10, 32))
        self.assertFalse(density_ge(10, 32, 10, 8))

    def test_autonomous_monotone_halting_and_3hop_chain(self) -> None:
        cc = CoreCompass()
        cc.add_shell("p1", "The Helios Observatory was designed by architect Henrik Lindqvist in 1984.", title="Helios Observatory")
        cc.add_shell("p2", "Henrik Lindqvist spent his childhood in the coastal town of Marstrand.", title="Henrik Lindqvist")
        cc.add_shell("p3", "Marstrand is famous for the historic Carlsten Fortress overlooking the sea.", title="Marstrand")
        cc.add_shell("p4", "Bananas are rich in potassium and widely grown in tropical climates.", title="Bananas")

        # 1-hop query halts autonomously at 1 shell
        self.assertEqual(cc.navigate("Who designed Helios Observatory?", max_k=None), ["p1"])
        # 3-hop query traverses p1 -> p2 -> p3 autonomously
        self.assertEqual(
            cc.navigate("What fortress is in the childhood town of the Helios Observatory architect?", max_k=None),
            ["p1", "p2", "p3"],
        )
        # Unmatched query halts cleanly with empty list (stagnation Δ = ∅)
        self.assertEqual(cc.navigate("zxqjv_nonexistent_9999", max_k=None), [])

    def test_explicit_code_import_bridge(self) -> None:
        cc = CoreCompass()
        cc.add_shell("entry.py", "def handle_request(): return parse_payload()", title="handle_request", links=["helper.py"])
        cc.add_shell("helper.py", "def parse_payload(): return 42", title="parse_payload")
        cc.add_shell("noise.py", "def unrelated_math(): return 0", title="unrelated_math")
        self.assertEqual(cc.navigate("Bug inside handle_request when calling helper", max_k=2), ["entry.py", "helper.py"])


if __name__ == "__main__":
    unittest.main()
