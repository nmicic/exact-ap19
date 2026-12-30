# What the computation establishes

## Step and endpoints

Let $D$ be the primorial `19#`. Then $D=2\cdot3\cdot5\cdot7\cdot11\cdot13\cdot17\cdot19=9699690$. For $p=3159249467691543593$, the terms $p+jD$ with $0\le j\le18$ have span 174594420. The two neighbors have short composite witnesses.

```text
p − D   = 3159249467681843903 = 29 × 108939636816615307
p + 19D = 3159249467875837703 = 37 ×  85385120753401019
```

An equivalent form for checking arithmetic by hand is $D(325706230579+j)+6723083$.

### Why a smaller step cannot work

If the prime start is below 19, the member at index $j=p$ is composite. If the start exceeds 19, each prime $q\le19$ must divide the step. Otherwise the first $q$ terms contain a multiple of $q$ greater than $q$.

That leaves $p=19$. Every prime below 19 must divide the step. Their product is the primorial `17#`, equal to $D/19$. A smaller positive step must therefore have the form $mD/19$ for $1\le m\le18$. For each of these multipliers a term at index 1 through 18 is divisible by 23, except for $m=7$ and $m=11$. For those two, respectively, indices 2 and 6 give multiples of 43 and 29. [The test suite](../tests/test_search.py) checks this finite calculation. The attained minimum agrees with [A033188](https://oeis.org/A033188).

### Why the 19 terms are prime

Read [certificate.txt](../results/ap19/certificate.txt) in order, starting with 2 as a proven prime. Each line contains a number $n$, an integer $g$ and the distinct prime divisors $q$ of $n-1$. The [verifier](../results/ap19/verify_certificate.py) checks that the listed divisors have already been proved prime and that dividing out all their powers leaves 1. It checks

$$
g^{n-1}\equiv 1 \pmod n,\qquad
g^{(n-1)/q}\not\equiv 1 \pmod n\quad\text{for every listed }q.
$$

The order of $g$ is thus $n-1$. This requires at least $n-1$ units modulo $n$, forcing $n$ to be prime. There are 178 distinct primes in the proof, including 2. To generate another valid certificate with PARI/GP, run `gp -q -f results/ap19/make_certificate.gp`. Valid witnesses need not be unique.

## Evidence for the least start

Let $p_0=1424014323012131633$ be the published least AP19 start at step $D$ from [A033189](https://oeis.org/A033189). The [PAP tables](https://www.pzktupel.de/PAP/aprecords.php) credit Jarosław Wróblewski with the AP19 and AP20 at $p_0$. The AP19 at $p_0$ extends right, so the direct search starts at $p_0+1$.

| Search | Base interval | Reported bases |
|---|---|---:|
| 19 terms starting at $x$ | $[p_0+1,2^{62})$ | 2 |
| 18 terms starting at $z$ | $[p_0+D,p+D+1)$ | 13 |

Every AP19 at $x$ has an AP18 tail at $z=x+D$. Both $p_0+D$ and $p+D$ occur in the shifted results. For 10 of the 13 tails, $z-D$ is composite. For the other three, the primes at $z-D$ complete an AP19. The neighboring terms are $z-2D$ and $z+18D$.

| AP19 start $x$ | $x-D$ | $x+19D$ | Classification |
|---:|---|---|---|
| 1424014323012131633 | Composite | Prime | Extends right |
| 1424014323021831323 | Prime | Composite | Extends left |
| 3159249467691543593 | Composite | Composite | Exact |

The two searches agree on $p_0<x\le p$. Both recover $p_0+D$ and $p$. Only the shifted search tests the tail corresponding to $x=p_0$.

### What the audit checks

[bases.csv](../results/ap19/bases.csv) lists the reported starts by length. A row $(k,b)$ denotes the terms $b+jD$ for $0\le j<k$. The same base can occur at both lengths.

[verify.py](../verify.py) checks the file hashes and certificate. With `--audit` it also checks the row counts, bounds, uniqueness within each length and both shifted boundary hits. It uses PARI/GP `isprime` to prove the listed terms, test the preceding term of each tail and classify the extensions. It compares the reconstructed starts with the direct starts in the overlap.

The base table contains positive results only. The minimum-start claim assumes the published lower bound and complete enumeration by the shared sieve. Neither the table nor its hashes establish that no start was missed. The exact-length certificate is independent of these assumptions.

## Reference implementation

[search.py](../search.py) sieves bounded intervals of starts. For each sieving prime $q$, it crosses out starts with a term divisible by $q$ and at least $q^2$. This preserves a term equal to $q$.

By default, the reference search treats $n<2$ as nonprime, uses trial division for $2\le n\le5000^2$ and calls PARI/GP `isprime` above $5000^2$. If GP is missing, exits nonzero, writes to stderr or returns an invalid or incomplete response, `search.py` exits with status 2. Discard any partial CSV in these cases.
