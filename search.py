#!/usr/bin/env python3
"""Find all exact k-term prime APs in a small interval (2 <= lo < hi)."""

import argparse
import csv
from math import isqrt
import subprocess
import sys


def primes(limit):
    keep = bytearray(b"\1") * (limit + 1)
    for n in range(2, isqrt(limit) + 1):
        if keep[n]:
            keep[n * n :: n] = bytes((limit - n * n) // n + 1)
    return [n for n in range(2, limit + 1) if keep[n]]


def prime_flags(values, small, limit):
    """Trial division through sqrt(n), or PARI/GP proof for larger n."""
    flags = {}
    pending = []
    for n in sorted(values):
        if n < 2:
            flags[n] = False
        elif n <= limit * limit:
            flags[n] = True
            for q in small:
                if q * q > n:
                    break
                if n % q == 0:
                    flags[n] = False
                    break
        else:
            pending.append(n)
    for i in range(0, len(pending), 256):
        group = pending[i : i + 256]
        commands = "".join(f"print(isprime({n}))\n" for n in group)
        try:
            run = subprocess.run(["gp", "-q", "-f"], text=True, capture_output=True,
                                 input=commands + 'print("DONE")\nquit\n')
        except FileNotFoundError as e:
            raise RuntimeError("Large terms need PARI/GP. Install gp on PATH.") from e
        lines = run.stdout.splitlines()
        if (run.returncode or run.stderr or len(lines) != len(group) + 1
                or lines[-1] != "DONE" or set(lines[:-1]) - {"0", "1"}):
            raise RuntimeError("Incomplete or invalid PARI/GP response")
        flags.update({n: flag == "1" for n, flag in zip(group, lines)})
    return flags


def search(lo, hi, length, step, block=65536, limit=5000):
    """Yield every prime run as (first, last, preceding_prime, following_prime)."""
    if lo < 2 or hi <= lo or length < 2 or step <= 0 or block < 1 or limit < 2:
        raise ValueError("Need 2 <= lo < hi, length >= 2, step >= 1, block >= 1, limit >= 2")
    offsets = range(0, length * step, step)
    small = primes(limit)
    for start in range(lo, hi, block):
        end = min(start + block, hi)
        alive = bytearray(b"\1") * (end - start)
        for q in small:
            if q * q > end - 1 + offsets[-1]:
                break
            for h in offsets:
                # The term q itself is prime. Smaller composite multiples have
                # already been removed by a prime less than q.
                first = max(start, q * q - h)
                first += (-first - h) % q
                if first < end:
                    alive[first - start :: q] = bytes((end - 1 - first) // q + 1)
        bases = [start + i for i, bit in enumerate(alive) if bit]
        # Verify the original terms and flanks, even outside the base interval.
        for i in range(0, len(bases), 256):
            group = bases[i : i + 256]
            needed = {p + j * step for p in group for j in range(-1, length + 1)}
            good = prime_flags(needed, small, limit)
            for p in group:
                if all(good[p + h] for h in offsets):
                    yield p, p + offsets[-1], good[p - step], good[p + length * step]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lo", type=int, required=True, help="first base to test")
    parser.add_argument("--hi", type=int, required=True, help="exclusive upper bound on the base")
    parser.add_argument("--length", type=int, required=True, help="term count k (>= 2)")
    parser.add_argument("--step", type=int, required=True, help="common difference (>= 1)")
    parser.add_argument("--all-starts", action="store_true", help="include runs that extend")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["first", "last", "preceding_prime", "following_prime", "exact"])
    try:
        for first, last, left, right in search(args.lo, args.hi, args.length, args.step):
            exact = not (left or right)
            if args.all_starts or exact:
                writer.writerow([first, last, int(left), int(right), int(exact)])
    except (ValueError, RuntimeError) as err:
        parser.exit(2, f"{err}\n")


if __name__ == "__main__":
    main()
