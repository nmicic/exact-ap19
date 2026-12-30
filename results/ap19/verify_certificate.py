#!/usr/bin/env python3
"""Check the exact AP19 with integer arithmetic alone.
Each line gives n, a proposed element of order n - 1 modulo n, then all
distinct prime divisors of n - 1. Smaller claims must already be proved.
An element of order n - 1 means n has at least n - 1 units, so n is prime.
This check proves exact length, independently of any claim of minimality."""
from pathlib import Path
import json
P=3_159_249_467_691_543_593
D=2*3*5*7*11*13*17*19
def require(cond,detail):
    if not cond: raise ValueError(detail)
def verify(lines):
    proven={2}
    for line in lines:
        n,g,divisors=line.split(' ',2)
        n,g,divisors=int(n),int(g),json.loads(divisors)
        require(n>2 and n not in proven and 1<g<n,n)
        require(isinstance(divisors,list) and len(divisors)>0,n)
        require(pow(g,n-1,n)==1,('not a unit of order dividing n-1',n))
        remainder=n-1
        for q in divisors:
            require(type(q) is int and q in proven and remainder%q==0,('unproved or invalid divisor',n,q))
            while remainder%q==0:remainder//=q
            require(pow(g,(n-1)//q,n)!=1,('order too small',n,q))
        require(remainder==1,('factor missing',n,remainder))
        proven.add(n)
    terms=[P+j*D for j in range(19)]
    require(all(t in proven for t in terms),'AP proof incomplete')
    for value,divisor in ((P-D,29),(P+19*D,37)):
        require(1<divisor<value and value%divisor==0,('missing composite witness',value))
    return terms,len(proven)
if __name__=='__main__':
    terms,n=verify(Path(__file__).with_name('certificate.txt').read_text().splitlines())
    print('PASS. Verified 19 prime terms with',n,'distinct primes in the proof, including 2.')
    print('Step',D)
    print('Left neighbor',P-D,'= 29 x',(P-D)//29)
    for i,t in enumerate(terms): print(f'{i:2d}  {t}  prime')
    print('Right neighbor',P+19*D,'= 37 x',(P+19*D)//37)
