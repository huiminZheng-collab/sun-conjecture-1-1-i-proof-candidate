"""Even cases with a specified pair of short sums and two parity classes."""
from collections import Counter
from functools import lru_cache
from sun_heavy_supports import (enumerate_heavy, charts, witness, capacity,
                                check_widths, triple_floor, prune, forced_grid)
from sun_parity_reserve_audit import divisors


def basic(n):
    t, m = (n+3)//8, (n+7)//4+1
    T=t+1
    assert n%2==0 and n>=40
    assert n//2%T and 2*T<=min(m,n//3-1)
    assert n-2*T>=n//2+2
    if n%3==0:
        R=n//3
        assert R//2>=T and R-2*T<T
        assert 2*(m+2*t+1)>n and 24*(R-T)<=5*n
        assert n-2*(R-T)>n//2+2


@lru_cache(None)
def route(n,e,co):
    t,m = (n+3)//8, (n+7)//4+1
    if e==3 and co==(0,1,2):
        return "index3"
    if e in (1,2) and co==(0,1,2):
        u=t+int(n>8*t)
        w=2*t-1+int(n>8*t)
        if (2*(u+1)<=m+1+int(u>t)
                and n-2*(u+1)>=n//2+2
                and all(f+2*n//f-2<=n-2*(u+1) or f==3 for f in divisors(n) if 3<=f<n)
                and 4*(w+1)>=n and w-2*u+m-2*t>=1):
            if e==2 and w-2*u+m-t>=4:
                return "parity3"
            if e==1 and check_widths(n,u,w):
                return "unit3"
    if e==2 and co in ((0,1,3),(0,1,2,3)):
        # Two (0,1) pairs and the remaining (0,3) pairs give [0,3t-4].
        w = 3*t-4
        if 4*(w+1)>=n and w-2*t+m-t>=4:
            return "parity4"
    if e==1 and witness(n,co):
        return "reserve"
    if e==1 and len(co)==3 and capacity(n,co):
        return "capacity"
    if e==1 and n==44 and co in ((0,1,6,7),(0,3,5,8)) and prune(n,t+1,co):
        return "prune"
    return None


def check(n):
    basic(n)
    T=(n+3)//8+1
    counts=Counter()
    failures=set()
    for s in enumerate_heavy(n,T):
        f=next(charts(n,s),None)
        if not f:
            if triple_floor(n,T,s):
                counts["floor"]+=1
            elif (n==52 and len(s)==4
                  and all(x and (len(x)>1 or x.intersection(s)) for x in forced_grid(n,T,s))
                  and prune(n,T,s)):
                counts["prune"]+=1
            else:
                failures.add(s)
            continue
        e,co=f
        co=min(co,tuple(co[-1]-x for x in reversed(co)))
        tag=route(n,e,co)
        if tag:
            counts[tag]+=1
        else:
            failures.add((e,co))
    print(n,dict(counts),"failures",len(failures),sorted(failures,key=str)[:6],flush=True)
    return failures


if __name__=="__main__":
    import sys
    if not __debug__:
        raise RuntimeError("Enable assertions")
    args=list(map(int,sys.argv[1:])) or range(40,126,2)
    failed=[n for n in args if check(n)]
    if failed:
        raise SystemExit(f"Unfinished: {failed}")
