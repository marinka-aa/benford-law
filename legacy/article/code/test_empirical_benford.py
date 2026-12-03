"""Small deterministic tests for the first-digit parser and metrics."""
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from empirical_benford import first_digit, first_digit_int, metrics  # noqa: E402


class FirstDigitTests(unittest.TestCase):
    def test_decimal_boundaries(self):
        self.assertEqual(first_digit("1"), 1)
        self.assertEqual(first_digit("9.999999999999999"), 9)
        self.assertEqual(first_digit("10"), 1)
        self.assertEqual(first_digit("0.1"), 1)
        self.assertEqual(first_digit("0.099999"), 9)
        self.assertEqual(first_digit(Decimal("1E+100")), 1)
        self.assertIsNone(first_digit("0"))
        self.assertIsNone(first_digit("nan"))

    def test_exact_integer_parser(self):
        self.assertEqual(first_digit_int(2**10), 1)
        self.assertEqual(first_digit_int(10**50), 1)
        self.assertEqual(first_digit_int(-987), 9)

    def test_metrics_are_normalized(self):
        result = metrics([1, 2, 3, 4, 5, 6, 7, 8, 9])
        self.assertEqual(result["n"], 9)
        self.assertAlmostEqual(sum(result[f"p{d}"] for d in range(1, 10)), 1.0)


if __name__ == "__main__":
    unittest.main()
