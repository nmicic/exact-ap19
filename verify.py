#!/usr/bin/env python3
"""Verify the exact AP19 certificate and optionally audit all reported bases."""

import argparse
from hashlib import sha256
from pathlib import Path
import re

from results.ap19.verify_certificate import D, P, verify
from search import prime_flags

BASE = Path(__file__).resolve().parent
DATA = BASE / "results/ap19"
KNOWN = 1_424_014_323_012_131_633


def check(ok, why):
    if not ok:
        raise ValueError(why)


def verify_files():
    seen = set()
    for line in (BASE / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        file = (BASE / name).resolve()
        check(file.is_relative_to(DATA) and name not in seen, "invalid manifest entry")
        check(sha256(file.read_bytes()).hexdigest() == digest, f"changed file {name}")
        seen.add(name)
    expected = {p.relative_to(BASE).as_posix() for p in DATA.rglob("*")
                if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts}
    check(seen == expected, "mismatch between manifest and evidence files")


def check_terms(lines, terms):
    expected = ["index,prime"] + [f"{i},{p}" for i, p in enumerate(terms)]
    check(lines == expected, "term table differs from the certificate")


def parse_bases(lines):
    """Read the two lists of starts. A base can appear at both lengths."""
    check(lines and lines[0] == "length,base", "invalid header")
    bounds = {19: (KNOWN + 1, 2**62), 18: (KNOWN + D, P + D + 1)}
    groups = {19: set(), 18: set()}
    for line in lines[1:]:
        match = re.fullmatch(r"(19|18),([1-9][0-9]*)", line)
        check(match is not None, "invalid base row")
        k, base = map(int, match.groups())
        lo, hi = bounds[k]
        check(lo <= base < hi, "base outside the reported interval")
        check(base not in groups[k], "duplicate base at the same length")
        groups[k].add(base)
    direct, tails = groups[19], groups[18]
    check(len(direct) == 2 and len(tails) == 13, "unexpected base counts")
    check({KNOWN + D, P + D} <= tails, "missing boundary tail")
    return direct, tails


def audit(lines):
    """Prove the reported progressions and classify their extensions."""
    direct, tails = parse_bases(lines)
    possible = {z - D for z in tails}
    # All positive terms go to PARI/GP, including the two adjacent terms.
    values = {x + j*D for x in direct | possible for j in range(-1, 20)}
    flags = prime_flags(values, [], 0)
    for x in direct | possible:
        check(all(flags[x + j*D] for j in range(1, 19)), f"nonprime tail at {x}")
    check(all(flags[x] for x in direct), "nonprime direct start")
    reconstructed = {x for x in possible if flags[x]}
    # The direct interval starts at KNOWN + 1. The shifted interval includes KNOWN + D.
    check(KNOWN in reconstructed, "published start failed")
    check(reconstructed - {KNOWN} == {x for x in direct if x <= P},
          "searches disagree in the overlap")
    flanks = {x: (flags[x - D], flags[x + 19*D]) for x in direct | reconstructed}
    check(flanks == {KNOWN: (False, True), KNOWN + D: (True, False), P: (False, False)},
          "unexpected AP19 starts or extensions")
    return flanks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true",
                        help="prove the listed progressions and classify their flanks with GP")
    args = parser.parse_args()
    verify_files()
    check(D == 9_699_690, "wrong step")
    terms, nodes = verify((DATA / "certificate.txt").read_text().splitlines())
    check(terms[0] == 3_159_249_467_691_543_593 and terms[-1] == 3_159_249_467_866_138_013,
          "unexpected endpoints")
    check_terms((DATA / "terms.csv").read_text().splitlines(), terms)
    print(f"Certificate valid. Exactly 19 primes from {P} to {terms[-1]} with step {D}.")
    print(f"Checked {nodes} primes in the certificate and both composite neighbors.")
    if args.audit:
        flanks = audit((DATA / "bases.csv").read_text().splitlines())
        for x, (left, right) in sorted(flanks.items()):
            verdict = "extends left" if left else "extends right" if right else "exact"
            print(f"{x}  {verdict}")
        print("Verified 2 reported AP19s and 13 reported AP18 tails.")
        print("This audit cannot establish search completeness.")


if __name__ == "__main__":
    main()
