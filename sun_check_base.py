"""Verify contradiction witnesses by addition and count every covered profile."""
from collections import Counter
from math import comb, gcd
from pathlib import Path
import gzip
import json


def check(caps, cert):
    n = len(caps)+1
    assert n in (4,6,8,9) and all(type(a) is int and 0<=a<n for a in caps)
    assert sum(caps)==2*n-1
    residues = [i for i,c in enumerate(caps,1) if c]
    sizes = [caps[i-1] for i in residues]
    # For each row take the first x_j positions of residue j. An exchange
    # in any partial row shows that all lifts in that residue are equal.
    partial = set()
    weights = [[0]*c for c in sizes]
    total = 0
    for a,*x in cert:
        assert type(a) is int and len(x)==len(sizes) and sum(x) in (n,n+1)
        s = sum(i*b for i,b in zip(residues,x))
        assert s%n==0
        total += a*s
        for j,b in enumerate(x):
            assert type(b) is int and 0<=b<=sizes[j]
            if 0<b<sizes[j]:
                partial.add(j)
            for pos in range(b):
                weights[j][pos] += a
    for j, column in enumerate(weights):
        if j in partial:
            assert sum(column)%n==0
        else:
            assert all(w%n==0 for w in column)
    assert total%(n*n)!=0
    # Apply every unit to the actual list, no canonicalization or search.
    orbit = set()
    for u in range(1,n):
        if gcd(u,n)==1:
            new = [0]*(n-1)
            for i,k in enumerate(caps,1):
                new[(u*i)%n-1] = k
            orbit.add(tuple(new))
    return orbit


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    covered = {n:set() for n in (4,6,8,9)}
    counts = Counter()
    with gzip.open(Path(__file__).with_name("sun_base.jsonl.gz")) as f:
        for line in f:
            caps, cert = json.loads(line)
            n = len(caps)+1
            images = check(caps,cert)
            assert covered[n].isdisjoint(images)
            covered[n].update(images)
            counts[n]+=1
    for n, profiles in covered.items():
        # Stars and bars, subtracting one class at least n (two impossible).
        expected = comb(3*n-3,n-2)-(n-1)*comb(2*n-3,n-2)
        assert len(profiles)==expected
        print(n, counts[n], "witnesses,", expected, "profiles covered")


if __name__=="__main__":
    main()
