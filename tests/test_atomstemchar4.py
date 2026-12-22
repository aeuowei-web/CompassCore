from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1].joinpath("src")))
from corecompass.atomstemchar4 import AtomStemChar4, _clean, _grams, _stems
from corecompass.bit_algebra import delta_bit_p2


class RankingTests(unittest.TestCase):
    def test_text_channels(self):
        self.assertEqual(_clean("Gala-\nxies café"), "galaxies cafe")
        self.assertEqual(_stems("galaxies running"), "galaxy run")
        self.assertEqual(dict(_grams("aaaaa abc")), {"aaaa": 2})

    def test_rank(self):
        index = AtomStemChar4({"x": "board", "y": "galaxies", "a": "galaxies"})
        self.assertEqual(index.rank("galaxy"), ["y", "a", "x"])
        self.assertEqual(index.rank(""), ["x", "y", "a"])
        self.assertEqual(index.rank("galaxy galaxy", 1), ["y"])
        self.assertEqual(index.rank("galaxy", 0), [])
        with self.assertRaises(ValueError):
            index.rank("galaxy", -1)
        with self.assertRaises(ValueError):
            AtomStemChar4({})

    def test_truncation_boundary(self):
        a, b = 46341, 46340
        self.assertEqual((a*a*a*a).bit_length() - (b*b*b*b).bit_length(), 1)
        self.assertEqual(delta_bit_p2(a, b), 0)
