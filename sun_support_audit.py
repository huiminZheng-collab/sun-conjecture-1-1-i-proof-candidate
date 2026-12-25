"""Cross-check selected algorithms. This is separate from the exhaustive proof."""
from random import Random
from math import gcd
from sun_heavy_supports import (divisors, candidates, feasible, forced_grid,
                                odd_composite)
from sun_triple_capacity import possible_j


def run():
    rng = Random(1817)
    total = 0
    for n in range(15,116,2):
        if not odd_composite(n):
            continue
        L = (n+3)//8+1
        for g in divisors(n*n):
            if n//gcd(g,n)<=L:
                continue
            fast = set(candidates(n,L,g))
            # Compare directly with ALL y via the unreduced triangle.
            expected = set()
            for y in range(n*n):
                if y%n in (0,g%n):
                    continue
                vals={}
                bad=False
                for j in range(L+1):
                    for i in range(L-j+1):
                        z = (i*g+j*y)%(n*n)
                        if vals.setdefault(z%n,z)!=z:
                            bad=True
                            break
                    if bad:
                        break
                if not bad:
                    expected.add(y)
                total += 1
            assert fast == expected, (n,g)
    print("triangle checks",total,flush=True)
    for _ in range(12000):
        n=rng.randrange(15,116,2)
        d=rng.randrange(2,9)
        x=rng.choice([z for z in range(1,d) if gcd(z,d)==1])
        A,B,C=[rng.randrange(n) for i in range(3)]
        N=rng.randrange(n-2*((n+3)//8),n+1)
        w=rng.randrange(-2*n,2*n+1)
        direct={s//n for b in range(B+1) for c in range(C+1)
                if 0<=N-b-c<=A and (s:=x*b+d*c+w)%n==0}
        assert direct==set(possible_j(n,x,d,pow(d,-1,x),A,B,C,N,w))
    print("capacity comparisons",12000,flush=True)
    for n in [15,21,25,27,33]:
        L=(n+3)//8+1
        for g in divisors(n*n):
            if n//gcd(g,n)<=L:
                continue
            for y in candidates(n,L,g):
                s=(0,g,y)
                assert feasible(n,L,s)
                grid=forced_grid(n,L,s)
                full = {(a*g+b*y)%(n*n) for b in range(L+1) for a in range(L-b+1)}
                sub = {(a*g+b*y)%(n*n) for b in range(L) for a in range(L-b)}
                ref=[set() for _ in range(n)]
                for p in full:
                    for q in sub:
                        ref[(p-q)%n].add((p-q)%(n*n))
                assert ref==grid
    print("small triangle outside positions OK")


if __name__=="__main__":
    run()
