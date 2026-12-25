"""Audit integer inequalities only. No input sequences or conjecture tests."""

from math import gcd, isqrt
from itertools import product


def odd_composite(n):
    return n % 2 and any(n % p == 0 for p in range(3, isqrt(n) + 1, 2))


def check_parameters(n):
    t = (n + 3) // 8
    m = (n + 7) // 4 + 1
    assert 3 * (2 * t + 1) <= n
    assert m - t >= 4
    b = min(m, n // 3)
    assert b >= 5 and 4 * b >= n + 5
    assert 3*b + 3*m - t >= n + 11
    if n < 173:
        return
    short = t + int(t < 32)
    assert t >= 22 and 9*short-27 > n
    assert 2*short <= min(m+1, n//3-1)
    if n >= 253:
        assert 2*8**3 <= t*t
    else:
        assert n*n > 25*1024
        assert n % 49 != 0 or (n//7)**2 > 1024
        assert 1024 < 7*short*short
        assert m >= 46 and 2*(m-7)-t >= 46
    assert n*n > 9*64*short and 5*(2*t+1) > n
    if n % 3 == 0:
        r = n // 3
        assert r//2 >= t+1 and r-2*(t+1) <= t+1
        assert m+2*t+1 > n/2 and (r-t-1)*24 <= 5*n
    for d in range(3, 9):
        w = d*(short-d)+2*(d-1)-(d-1)**2
        assert w >= 3*short-9 and 3*w > n
        if t >= 32 or d < 8:
            assert m-d+1 >= (d-1)**2
        assert m+w-2*(short-1)-t-8 > 0
    u = t if n < 8*t else t+1
    w = 2*t-1 if u == t else 2*t
    assert 2*(u+1) <= m+1 and 3*(2*(u+1)+1) <= n
    assert 4*(w+1) > n and w-2*u+m-2*t >= 1
    assert n-13+5*(w+1) >= 2*n-1


def check_intervals():
    # Check all parity choices of the two exterior lengths, including empty.
    for c1, c2 in product(range(6, 101), range(101)):
        k2 = c2 // 2
        for k1 in range(c1//2-2, c1//2+4):
            assert 0 <= k1 <= c1
            a, b = c1 - 2*k1, c2 - 2*k2
            losses = [abs(a+b), abs(a), abs(b)]
            assert sum(losses) <= 14
            if k1 in (c1//2, c1//2+1):
                assert max(losses) <= 2
                assert sum(max(0, h-1) for h in losses) <= 2
    # Build the actual reserve for every primitive support of diameter 3..8.
    checked = 0
    for d in range(3, 9):
        for mask in range(1, 1 << (d-1)):
            interior = [i for i in range(1, d) if mask >> (i-1) & 1]
            if gcd(d, *interior) != 1:
                continue
            sums = {0}
            for _ in range(d-1):
                current = {s % d for s in sums}
                for x in interior:
                    endpoint = 0 if 2*x >= d else d
                    choices = {s+v for s in sums for v in (x, endpoint)}
                    if len(current) == d or len({s % d for s in choices}) > len(current):
                        sums = choices
                        break
                else:
                    raise AssertionError((d, interior, sums))
            for t in (23, 32):
                if d == 8 and t == 23:
                    x = min(min(i, d-i) for i in interior if i % 2)
                    sums8 = {a*x + b*8 + (3-b)*x
                             for a in range(5) for b in range(4)}
                    assert max(sums8)-7 <= 29 and 49-min(sums8) <= 46
                    first = sums8
                else:
                    first = sums
                lo, hi = max(first)-d+1, min(first)+d*(t-d)+d-1
                actual = {s+j*d for s in first for j in range(t-d+1)}
                assert set(range(lo, hi+1)) <= actual
                assert hi-lo >= 3*t-9
            checked += 1
    return checked


if __name__ == "__main__":
    for n in range(15, 10002, 2):
        if odd_composite(n):
            check_parameters(n)
    print("odd composite parameter bounds through 10001 passed")
    print("reserve supports checked at lengths 23 and 32:", check_intervals())
    small = [n for n in range(15, 173, 2) if odd_composite(n)]
    print("odd composite moduli below cutoff, excluding 9:", len(small), small)
