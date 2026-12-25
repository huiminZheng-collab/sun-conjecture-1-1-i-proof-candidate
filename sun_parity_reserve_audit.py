"""Integer parameter checks for the even completion and small odd reserve.

No search over conjecture inputs. Run without Python's -O flag.
"""
from collections import Counter
from math import gcd, isqrt
from sun_reduction_bounds import odd_composite


def divisors(h):
    for f in range(1, isqrt(h)+1):
        if h % f == 0:
            yield f
            if f*f != h:
                yield h//f


def even(n):
    h, t = n//2, (n+3)//8
    r = h-2*t
    k, b = n-t, h-t
    height = (3*n-8)//4
    assert t == (h+1)//4 and 2*r >= h-1 and height <= 2*b
    assert min(3*r, 3*h+r-2*max(0, height-r)) > r+h-2
    for d in divisors(h):
        if 2 <= d < h:
            assert min(2*r, r+h+r-2*h//d+1) > r+d-2
    for d in divisors(n):
        if 2 <= d < n:
            assert 2*b > d-2 and d+n//d < 2*b+3
            assert k-n//d > d-2
            if d > 2:
                assert d+2*n//d <= n-2*t+2
    m = n-height
    B = min(m-1,n//3)
    assert 2*B>h and m-t>=4 and 2*((t+1)//2)<=h-B
    for d in divisors(n):
        R=n//d
        if d>=3 and R>t:
            assert m+t+1>R and (m>=R or d==3)
            for f in divisors(n):
                if not 3<=f<n or d==3 and f in (R,h):
                    continue
                assert 2*(h-R)>f-2 and (f+n//f<2*(h-R)+3 or f==3)
                assert n-R-n//f>f-2 and n+t+1-2*R>f-2
                if (d,f)!=(3,3):
                    assert f+2*n//f-2<=n-R
    if 2*m<=n-t-1:
        assert 4*B>=n+4 and B>=4 and 3*B+3*m-t>=n+11
        W=n-3*B
        if W>=1:
            assert W<=m-2 and 4*W<=n and m+t+1>=(4*W+2)//3+2
            assert n+3*t-6>=6*t and n+m>=4*t+2*W+1
    if n>=254:
        u=t+int(n>8*t)
        w=2*u-1-int(u>t)
        assert 4*(w+1)>=n and 2*(u+1)<=m+1+int(u>t)
        assert w-2*u+m-2*t>=1 and w-2*u+m-t-4>=0
        assert n>=6*(u+1)+3 and 3*(3*t-9)>n and 9*t-27>n
        assert 5*(2*t+1)>n and n*n>36*56*t
        if n%3==0:
            R=n//3
            v=R-t-1
            assert v<=m and R-2*t-2<t+1 and n-2*v>=h+2
            assert 2*(m+2*t+1)>n and 24*v<=5*n
        if n%4==0:
            assert n//4<2*t+1 or n==8*t+4


def supports(d):
    for mask in range(1, 1 << (d-1)):
        support = {0, d} | {i for i in range(1, d) if mask >> (i-1) & 1}
        if gcd(*support) == 1:
            yield support


def reserve(support, t):
    d = max(support)
    def orient(x):
        return support if x in support else {d-z for z in support}

    if d == 3:
        support = orient(1)
        pairs = [(0, 1)] * 2
    elif d <= 6:
        pairs, residues = [], {0}
        for _ in range(d-1):
            for x in sorted(support-{0,d}):
                new = residues | {(z+x) % d for z in residues}
                if len(residues) == d or len(new) > len(residues):
                    pairs.append((0, x))
                    residues = new
                    break
            else:
                raise AssertionError(support)
    elif d == 7:
        if {1,6} <= support:
            pairs = [(0,1)]*3 + [(6,7)]*3
        else:
            x = min(min(y, 7-y) for y in support-{0,7})
            support = orient(x)
            pairs = [(0,x)]*3 + [(x,7)]*3
    elif {1,7} <= support:
        pairs = [(0,1)]*3 + [(7,8)]*4
    elif {1,7} & support:
        support = orient(1)
        pairs = [(0,1)]*2 + [(1,8)]*5
    else:
        support = orient(3)
        pairs = [(0,3)]*3 + [(3,8)]*4
    assert len(pairs) == d-1
    lo = sum(max(p) for p in pairs)-d+1
    loss = (d-1)**2 - sum(min(p) for p in pairs)
    hi = t*d - loss
    pairs += [(0,d)] * (t-d+1)
    used = Counter(x for p in pairs for x in p)
    assert set(used) <= support and max(used.values()) <= t
    sums = {0}
    for p in pairs:
        sums = {x+y for x in sums for y in p}
    assert not set(range(lo,hi+1))-sums
    return support, used, lo, loss, hi-lo


def small(n):
    t, m = (n+3)//8, (n+7)//4+1
    T = t+1
    assert 2*T <= min(m+1, n//3-1) and (T+2)*(T+1)//2 > n
    assert 9*T-20 > n and n*n > 9*max(1024,64*T)
    assert T*T > max(128,n)
    for M in range(9,T+1):
        assert 4*n+M*M < 4*M*(T+1)
        for x in range(1,M):
            if gcd(x,M) != 1:
                continue
            b0 = n*pow(x,-1,M) % M
            def cost(b):
                a = (n-b*x)//M
                assert a*M+b*x == n
                return max(abs(a),abs(b),abs(a+b))
            assert min(cost(b0),cost(b0-M)) <= T
    u = t+int(n > 8*t)
    w = 2*t-1+int(n > 8*t)
    assert 2*(u+1) <= min(m+1+(not n%2 and u>t),n//3-1)
    assert 4*(w+1)>=n+(n%2) and w-2*u+m-2*t>=1 and 5*(w+1)>n+12
    if not n%2:
        assert n//2%T and 2*T<=m and 3*(t-1)>n//3
        assert n*n>16*56*T and n*n>36*24*T
        assert n*n>16*1024 or n%4 or n==128
        assert n*n>36*384
        assert 2*T+1>n//5 and 3*T>n//3
        assert n-2*(u+1)>=2*n//3+1 and w-2*u+m-t-4>=0
        assert 2*(m+2*t+1)>n
    assert m > 22
    for d in range(3,9):
        for support in supports(d):
            sup, used, left, right, width = reserve(support, t)
            assert width >= 3*t-4 and 3*(width+1) > n
            assert width + m - 3*t - 8 >= 0
            margins = []
            for j in set(range(1,d))-sup:
                for z,e,loss in [(j-1,0,left),(j+1,d,right)]:
                    b = m-t+used[z] if z in sup else n-2*t
                    extra = max(0,b-t) if e == z else 0
                    margins.append(b+abs(e-z)*t+extra-loss)
            assert min(margins,default=0)>=0, (n, sup, margins)
            yield margins


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for n in range(10,10001,2):
        even(n)
    print("even parameter bounds passed for 10..10000")
    cases = [n for n in range(117,173,2) if odd_composite(n)]
    checks = [group for n in cases for group in small(n)]
    margins = [m for group in checks for m in group]
    print(cases)
    print("support cases",len(checks),"endpoint directions",len(margins),
          "minimum margin",min(margins))
    cases = [n for n in range(117,173,2) if not odd_composite(n)]
    checks = [group for n in cases for group in small(n)]
    margins = [m for group in checks for m in group]
    print("prime 117..171 support cases",len(checks),"endpoint directions",len(margins),
          "minimum margin",min(margins))
    checks = [group for n in range(126,254,2) for group in small(n)]
    margins = [m for group in checks for m in group]
    print("even 126..252 support cases",len(checks),"endpoint directions",len(margins),
          "minimum margin",min(margins))
