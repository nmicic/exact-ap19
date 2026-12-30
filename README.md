# Arithmetic progressions of exactly 19 primes

**Nenad Mićić** · [ORCID](https://orcid.org/0009-0005-6816-8621) · 30 December 2026 · [Citation](CITATION.cff) · [Zenodo v1.0.0](https://doi.org/10.5281/zenodo.25793811)

The least start found for an arithmetic progression of **exactly 19 primes** (AP19) at the minimum step $19\#$ is **3159249467691543593**. The step is the product of the primes through 19.

| First term | Common difference | Last term |
|---:|---:|---:|
| 3159249467691543593 | 9699690 | 3159249467866138013 |

The [certificate](results/ap19/certificate.txt) proves exact length. The minimum-start claim relies on the [published ordinary minimum](https://oeis.org/A033189) and the completeness of two searches that share a sieve.

[All 19 terms](results/ap19/terms.csv) · [Proof and search intervals](docs/method.md) · [Reported bases](results/ap19/bases.csv)

## Why the first AP19 does not qualify

For step $d$, all $p+jd$ with $0\le j<19$ must be prime. Both $p-d$ and $p+19d$ must be nonprime. Other primes can occur between terms.

Jarosław Wróblewski’s [2008 progression](https://www.pzktupel.de/PAP/aprecords.php) at this step contains **20** primes. Its first 19 terms extend to the right. Its last 19 extend to the left.

![The first two runs extend to the same AP20. The third has two composite neighbors.](docs/exact.svg)

The exact-length first and last terms correspond to [A354743](https://oeis.org/A354743) and [A354744](https://oeis.org/A354744).

## Verify

Run from the repository root with Python 3.10 or later. The certificate check uses only the standard library.

```sh
python3 verify.py
```

This checks the file hashes, the recursive primality certificate for all 19 terms and both composite neighbors. With PARI/GP installed and `gp` on `PATH`, also run

```sh
python3 verify.py --audit
```

The audit proves the reported progressions, reconstructs the AP19 starts from the 18-term tails and compares the two searches on their common interval. It cannot detect a start omitted by both searches.

## Reference search

[search.py](search.py) enumerates starts in a half-open interval. Only the **start** is restricted to that interval. Later terms and neighbors may lie outside it.

```sh
python3 search.py --length 4 --step 6 --lo 2 --hi 100 --all-starts
python3 search.py --length 4 --step 6 --lo 2 --hi 100
```

The first command [reports](examples/step6.csv) 5, 11, 41 and 61. The second keeps only 41 and 61. The runs at 5 and 11 both extend to the progression 5, 11, 17, 23, 29.

To check the reported AP19 locally with PARI/GP, run

```sh
python3 search.py --length 19 --step 9699690 \
  --lo 3159249467691543592 --hi 3159249467691543595
```

Run `python3 -m unittest discover -s tests` for the regression suite. The [method](docs/method.md#reference-implementation) describes the reference implementation. The full search engine is separate.

## Citation and license

Mićić, Nenad (2026). *Arithmetic progressions of exactly 19 primes* (v1.0.0). Zenodo. [10.5281/zenodo.25793811](https://doi.org/10.5281/zenodo.25793811)

[GitHub release](https://github.com/nmicic/exact-ap19/releases/tag/v1.0.0) · [All versions](https://doi.org/10.5281/zenodo.25793810) · [Apache 2.0](LICENSE)
