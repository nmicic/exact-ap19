from math import isqrt
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from search import search, prime_flags
from verify import DATA, KNOWN, P, D, verify_files
from results.ap19.verify_certificate import verify


def prime(n):
    return n >= 2 and all(n % q for q in range(2, isqrt(n)+1))


class Reference(unittest.TestCase):
    def test_exhaustive_small_intervals(self):
        for k in range(2, 8):
            for d in range(1, 25):
                brute = [(p, p+(k-1)*d, prime(p-d), prime(p+k*d))
                         for p in range(2, 314) if all(prime(p+j*d) for j in range(k))]
                self.assertEqual(list(search(2, 314, k, d, block=17, limit=30)), brute)

    def test_endpoints(self):
        self.assertEqual(list(search(5, 6, 4, 6)), [(5, 23, False, True)])
        self.assertEqual(list(search(6, 11, 4, 6)), [])
        self.assertEqual(list(search(11, 12, 4, 6)), [(11, 29, True, False)])
        self.assertEqual(list(search(2, 3, 2, 1)), [(2, 3, False, False)])

    def test_example(self):
        here = Path(__file__).resolve().parents[1]
        args = [sys.executable, str(here/"search.py"), "--lo", "2", "--hi", "100",
                "--length", "4", "--step", "6"]
        self.assertEqual(subprocess.check_output(args+["--all-starts"], text=True),
                         (here/"examples/step6.csv").read_text())
        self.assertEqual(subprocess.check_output(args, text=True).splitlines()[1:],
                         ["41,59,0,0,1", "61,79,0,0,1"])

    def test_bad_arguments(self):
        for args in [(1, 3, 2, 1), (10, 10, 2, 1), (2, 3, 1, 1), (2, 4, 3, 0)]:
            with self.assertRaises(ValueError):
                list(search(*args))

    def test_step_exceptions(self):
        for m in range(1, 19):
            d = m * (D//19)
            if m in (7, 11):
                j, q = (2, 43) if m == 7 else (6, 29)
                self.assertEqual((19 + j*d) % q, 0)
            else:
                self.assertTrue(any((19+j*d) % 23 == 0 for j in range(1, 19)))

    def test_reject_gp_error(self):
        for rc, out, err in [(0, "1\n", ""), (0, "1\nDONE\n", "problem"), (1, "1\nDONE\n", "")]:
            with patch("search.subprocess.run", return_value=subprocess.CompletedProcess([], rc, out, err)):
                with self.assertRaises(RuntimeError):
                    prime_flags({P}, [], 0)

    @unittest.skipUnless(shutil.which("gp"), "PARI/GP required")
    def test_large_positive_and_negative_controls(self):
        self.assertEqual(list(search(P-1, P+2, 19, D)), [(P, P+18*D, False, False)])
        self.assertEqual(list(search(KNOWN, KNOWN+1, 19, D)), [(KNOWN, KNOWN+18*D, False, True)])
        self.assertEqual(list(search(KNOWN+D, KNOWN+D+1, 19, D)), [(KNOWN+D, KNOWN+19*D, True, False)])

    def test_certificate_and_corruption(self):
        verify_files()
        lines = (DATA/"certificate.txt").read_text().splitlines()
        self.assertEqual(verify(lines)[0], [P+j*D for j in range(19)])
        for wrong in [lines[:-1], lines[1:], lines + [lines[-1]], lines[:-1] + ["3 1 [2]"]]:
            with self.assertRaises(ValueError):
                verify(wrong)


if __name__ == "__main__":
    unittest.main()
