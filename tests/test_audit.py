from unittest import TestCase, skipUnless
from unittest.mock import patch
import shutil

from verify import DATA, D, KNOWN, P, audit, check_terms, parse_bases


class ReportedBases(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = (DATA / "bases.csv").read_text().splitlines()

    def test_terms(self):
        terms = [P + i*D for i in range(19)]
        rows = (DATA / "terms.csv").read_text().splitlines()
        check_terms(rows, terms)
        with self.assertRaisesRegex(ValueError, "term table"):
            check_terms(rows[:-1] + [f"18,{P}"], terms)

    def test_intervals(self):
        direct, tails = parse_bases(self.rows)
        self.assertEqual(direct, {KNOWN + D, P})
        self.assertEqual((len(tails), min(tails), max(tails)), (13, KNOWN + D, P + D))
        for index, value in [(1, f"19,{KNOWN}"), (1, f"19,{2**62}"),
                             (3, f"18,{KNOWN+D-1}"), (-1, f"18,{P+D+1}")]:
            changed = self.rows.copy()
            changed[index] = value
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "outside"):
                parse_bases(changed)

    def test_bad_rows(self):
        for changed in [[], self.rows[:-1], self.rows + [self.rows[1]],
                        self.rows + ["17,1"], self.rows + [f"18,{P},extra"],
                        self.rows[:-1] + [f"18,{P+D-1}"]]:
            with self.subTest(rows=len(changed)), self.assertRaises(ValueError):
                parse_bases(changed)

    def test_compare_reported_starts(self):
        # Force the two searches to disagree on the overlap.
        rows = self.rows.copy()
        rows[1] = f"19,{KNOWN+2}"
        with patch("verify.prime_flags", side_effect=lambda values, *_: dict.fromkeys(values, True)):
            with self.assertRaisesRegex(ValueError, "overlap"):
                audit(rows)

    def test_flank_disagreement(self):
        def wrong_flank(values, *_):
            rejected = {int(row.split(",")[1]) - D for row in self.rows[3:]}
            rejected -= {KNOWN, KNOWN + D, P}
            rejected.update({KNOWN - D, KNOWN + 20*D, P - D})
            # Deliberately classify the following neighbor of P as prime.
            return {v: v not in rejected for v in values}

        with patch("verify.prime_flags", side_effect=wrong_flank):
            with self.assertRaisesRegex(ValueError, "extensions"):
                audit(self.rows)

    @skipUnless(shutil.which("gp"), "PARI/GP required")
    def test_prove_bases(self):
        self.assertEqual(audit(self.rows), {
            KNOWN: (False, True), KNOWN + D: (True, False), P: (False, False)
        })
