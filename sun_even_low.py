"""Finite reduction for the smallest even moduli."""
from collections import Counter
from functools import lru_cache
from sun_heavy_supports import (enumerate_heavy, charts, capacity,
                                triple_floor, prune, forced_grid, consecutive, witness)
from sun_parity_reserve_audit import divisors
from math import gcd


def canonical(n,s):
    mod=n*n
    # Translation and a unit normalizing an ordered pair.
    return min(tuple(sorted((x-y)*inv%mod for x in s))
               for y in s for z in s if gcd(z-y,n)==1
               for inv in [pow(z-y,-1,mod)]) if any(
               gcd(z-y,n)==1 for y in s for z in s) else s


@lru_cache(None)
def test(n,s):
    t,m=(n+3)//8,(n+7)//4+1
    T=t+1
    f=next(charts(n,s),None)
    if f:
        e,co=f
        co=min(co,tuple(co[-1]-x for x in reversed(co)))
        if co==(0,1,2) and e==1 and consecutive(n):
            return 'gap'
        if co==(0,1,2) and e==2 and 4*(2*t+1)>=n and m-t>=3:
            return 'parity'
        if co in ((0,1,3),(0,1,2,3)) and t>=2:
            w=3*t-3
            if e==2 and 4*(w+2)>=n and w-3*t+m>=2:
                return 'parity4'
            if e==1 and consecutive(n,3):
                return 'unit4'
        if n==36 and e==3 and co==(0,1,2):
            return 'index3'
        if e==1 and witness(n,co):
            return 'reserve'
        if e==1 and len(co)==3 and capacity(n,co):
            return 'capacity'
    if triple_floor(n,T,s):
        return 'floor'
    grid=forced_grid(n,T,s)
    if all(grid):
        weak=any(sum(x%2==p for x in s)<2 for p in range(2))
        if prune(n,T,s,weak):
            return 'prune'
    elif n in (10,12,20) and prune(n,T,s,True,True):
        return 'free'
    return None


def check(n):
    t=(n+3)//8
    T,h=t+1,n//2
    m=(n+7)//4+1
    assert 10<=n<=38 and n%2==0 and 2*T<=m
    assert h%T or n==6*T
    for f in divisors(n):
        if not 2<=f<n:
            continue
        assert 2*(h-T)>f-2 and f+n//f<2*(h-T)+3 and n-T-n//f>f-2
        if f>=3 and f+2*n//f-2>n-2*T:
            if f==3:
                assert n==6*T
            else:
                assert f==h and 2*(n-m)<2*(n-T)-f+2
    failures=set()
    stats=Counter()
    for s in enumerate_heavy(n,t+1):
        r=canonical(n,s)
        tag=test(n,r)
        if tag:stats[tag]+=1
        else:failures.add(r)
    print(n,stats,'failures',len(failures),sorted(failures)[:10],flush=True)
    return failures


if __name__=='__main__':
    import sys
    if not __debug__:
        raise RuntimeError("Enable assertions")
    cases=list(map(int,sys.argv[1:])) or range(10,40,2)
    failed=[n for n in cases if check(n)]
    if failed:raise SystemExit(f"Unfinished: {failed}")
