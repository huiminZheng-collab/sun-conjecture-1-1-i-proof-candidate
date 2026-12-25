"""Build explicit linear contradictions for the four composite base cases."""
import gzip
import json
from pathlib import Path
from math import gcd

from sun_composite_exact import bounded, prime_powers, zero_compositions


def relation(rows, p, mod, original):
    """Return weights with zero left side and nonzero right side modulo mod.

    Eliminate pivots in input order. The remaining all-p-divisible rows
    are divided together, retaining the same names for their source rows.
    """
    pivots = {}
    next_rows = []
    for row, trace in rows:
        for j, (v, c) in pivots.items():
            if (a := row[j]):
                row = [(x-a*y) % mod for x, y in zip(row, v)]
                trace = [(x-a*y) % original for x, y in zip(trace, c)]
        col = next((i for i, x in enumerate(row[:-1]) if x % p), None)
        if col is not None:
            inv = pow(row[col], -1, mod)
            pivots[col] = ([inv*x % mod for x in row], [inv*x % original for x in trace])
        elif row[-1] % p:
            return [(mod//p)*x % original for x in trace]
        elif mod > p:
            next_rows.append(([x//p for x in row], trace))
    if next_rows:
        return relation(next_rows, p, mod//p, original)
    return None


def witness(n, caps):
    pts = tuple(i for i, c in enumerate(caps, 1) if c)
    counts = tuple(c for c in caps if c)
    possible = []
    for k in (n, n+1):
        for z in range(min(k, counts[0])+1):
            v = pts[0]*z
            tail = zero_compositions(n, k-z, pts[1:], counts[1:])
            possible.extend((((z, *w), -(s+v)//n) for w,s in tail[-v % n]))
    # A zero-weight row suffices as the exchange witness for a residue.
    partial = [next((i for i,(x,_) in enumerate(possible) if 0 < x[j] < cap), None)
               for j,cap in enumerate(counts)]
    matrix = [tuple(a if partial[i] is not None else int(a>0)
                    for i,a in enumerate(x)) + (b,) for x,b in possible]
    limit = 2*n
    while True:
        L = min(len(matrix), limit)
        for p,mod in prime_powers(n):
            rows = ((list(row), [0]*i+[1]+[0]*(L-i-1))
                    for i,row in enumerate(matrix[:L]))
            coeff = relation(rows, p, mod, mod)
            if coeff is None:
                continue
            chosen = {i:c*(n//mod)%n for i,c in enumerate(coeff) if c}
            for j,idx in enumerate(partial):
                if idx is not None and not any(
                        0 < possible[i][0][j] < counts[j] for i in chosen):
                    chosen[idx] = 0
            return [[a, *possible[i][0]] for i,a in chosen.items()]
        if L == len(matrix):
            raise ValueError((n,caps))
        limit *= 2


def main():
    dest = Path(__file__).with_name("sun_base.jsonl.gz")
    temp = dest.with_suffix(".pending")
    with temp.open("wb") as out, gzip.GzipFile(filename="", fileobj=out, mode="wb", mtime=0) as z:
        for n in (4,6,8,9):
            cnt = 0
            for caps in bounded(2*n-1, (n-1,)*(n-1)):
                if any(tuple(caps[u*i%n-1] for i in range(1,n)) < caps
                       for u in range(2,n) if gcd(u,n)==1):
                    continue
                cert = witness(n,caps)
                z.write((json.dumps([caps,cert], separators=(",",":"))+"\n").encode())
                cnt += 1
            print(n,cnt,flush=True)
    temp.replace(dest)


if __name__=="__main__":
    main()
