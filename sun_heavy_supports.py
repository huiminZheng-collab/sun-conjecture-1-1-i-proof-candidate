"""Exact enumeration of normalized heavy supports, not of original inputs."""
from math import gcd
from collections import Counter
from itertools import combinations, combinations_with_replacement
from functools import lru_cache
from sun_reduction_bounds import odd_composite
from sun_parity_reserve_audit import divisors
from sun_triple_capacity import capacity
from sun_small_support import prune


def feasible(n, length, support):
    # Each heavy class is available at least length times.
    residues = {0: 0}
    for _ in range(length):
        new = {}
        for y in residues.values():
            for a in support:
                z = (a+y) % (n*n)
                if new.setdefault(z % n, z) != z:
                    return False
        residues = new
    return True


def candidates(n, length, anchor):
    out = set()
    for b in range(1, n):
        if (b-anchor) % n == 0:
            continue
        if any(n//gcd(n, x) <= length for x in (b,b-anchor)):
            continue
        # Find one forced triangular collision. If none exists, retain all lifts.
        pair = next(((r,s) for s in range(1, length+1)
                     for r in range(-length, length-s+1)
                     if (r*anchor + s*b) % n == 0), None)
        for y in range(b, n*n, n):
            if pair and (pair[0]*anchor+pair[1]*y) % (n*n):
                continue
            if feasible(n, length, (0, anchor, y)):
                out.add(y)
    return sorted(out)


@lru_cache(200000)
def compatible(n,length,x,y):
    return feasible(n,length,(0,x,y))


def extend(n, length, support, possible):
    for index, x in enumerate(possible):
        child = support+(x,)
        if not feasible(n, length, child):
            continue
        yield child
        rest=[y for y in possible[index+1:] if compatible(n,length,x,y)]
        yield from extend(n, length, child, rest)


def enumerate_heavy(n, length):
    for anchor in sorted(divisors(n*n)):
        if n//gcd(n, anchor) <= length:
            continue
        yield from extend(n, length, (0,anchor), candidates(n,length,anchor))


def charts(n, support, max_span=8):
    modulus = n*n
    for a in support:
        for b in support:
            if a == b:
                continue
            for d in range(len(support)-1,max_span+1):
                g = gcd(d,modulus)
                if (b-a) % g:
                    continue
                step = (b-a)//g * pow(d//g,-1,modulus//g) % (modulus//g)
                for delta in range(step,modulus,modulus//g):
                    grid = {(a+i*delta) % modulus: i for i in range(d+1)}
                    if len(grid) != d+1 or not all(x in grid for x in support):
                        continue
                    coords = tuple(sorted(grid[x] for x in support))
                    if gcd(*coords)==1:
                        yield gcd(n,delta), coords


def verify_reserve(n, support, pairs, lo, hi):
    t, m, d = (n+3)//8, (n+7)//4+1, max(support)
    u, w = len(pairs), hi-lo
    used = Counter(v for pair in pairs for v in pair)
    if not set(used) <= set(support) or max(used.values()) > t:
        return False
    p = min(f for f in divisors(n) if f > 1)
    if n%2 and (2*(u+1)>m+1 or (p<n and 2*(u+1)>n-2*n//p-p+2)):
        return False
    if not n%2 and (u!=t or 2*(u+1)>m):
        return False
    if 4*(w+1) <= n or w-2*u+m-2*t < 1 or w < d:
        return False
    if n+2*t+1-2*u <= n-u:
        return False
    # Six adjacent values of k. Keeping the second component at floor(c2/2)
    # gives h0,h1,h2 with sum <=14. For the small cases use exact losses.
    if not check_widths(n,u,w):
        return False
    for j in set(range(1,d))-set(support):
        for z,e,loss in [(j-1,0,lo),(j+1,d,u*d-hi)]:
            b = m-u+used[z] if z in support else n-u-t
            remaining = b
            gain = b
            pos = z
            while remaining and gain+abs(e-z)*u < loss:
                pos += 1 if e else -1
                remaining = max(0,remaining-(n-m-used[pos] if pos in support else t))
                gain += remaining
            if gain+abs(e-z)*u < loss:
                return False
    sums = {0}
    for pair in pairs:
        sums = {x+y for x in sums for y in pair}
    return set(range(lo,hi+1)) <= sums


@lru_cache(None)
def check_widths(n,u,w):
    t, m = (n+3)//8, (n+7)//4+1
    if w>=11 and 5*(w+1)>=n+12 and w-2*u+m-10>=-1:
        return True
    for a in range(n-2*t):
        for b in range(min(a,n-2*t-1-a)+1):
            def width(i,j):
                h1,h2 = a-2*i,b-2*j
                width0 = 2*(n-u)+w-(n-m)-a-b-max(0,abs(h1+h2)-1)
                return width0+sum(max(0,c-t-max(0,abs(h)-1))
                                  for c,h in [(a,h1),(b,h2)])
            if all(width(i,j)>=n-w-2 for i in range(a+1) for j in range(b+1)):
                continue
            j = b//2
            rows = [width(i,j) for i in range(a+1)]
            start = 0
            for i,z in enumerate(rows):
                if z<n-w-2:
                    start=i+1
                elif (i-start)*(w+1)+min(rows[start:i+1])>=2*n-1:
                    break
            else:
                return False
    return True


@lru_cache(None)
def consecutive(n, span=2):
    t, m = (n+3)//8, (n+7)//4+1
    w = 2*t-1 if span==2 else 3*t-3
    saved = int(t>=2 and span==2)
    gap = w+2
    if 4*gap<n or w-2*t+m+saved-2*t<1:
        return False
    for a in range(n-2*t):
        for b in range(min(a,n-2*t-1-a)+1):
            def width(i,j):
                h1,h2 = a-2*i,b-2*j
                width0 = 2*(n-t)+w-(n-m-saved)-a-b-max(0,abs(h1+h2)-1)
                return width0+sum(max(0,c-t-max(0,abs(h)-1))
                                  for c,h in [(a,h1),(b,h2)])
            seen = {(a//2,b//2)}
            stack = list(seen)
            while stack:
                i,j = stack.pop()
                for x,y in [(i+1,j),(i-1,j),(i,j+1),(i,j-1)]:
                    if (0<=x<=a and 0<=y<=b and (x,y) not in seen
                            and width(x,y)>=n-gap-1):
                        seen.add((x,y))
                        stack.append((x,y))
            if (0,0) in seen and (span==2 or {(0,b),(a,0),(a,b)}<=seen):
                continue
            for sign in [1,-1]:
                if not any((i-k)*(j-l)*sign>=0 and
                           (abs(i-k)+abs(j-l))*gap+min(width(i,j),width(k,l))>=2*n-1
                           for i,j in seen for k,l in seen):
                    return False
    return True


@lru_cache(None)
def witness(n, support):
    d = max(support)
    t = (n+3)//8
    special = sorted((pair for pair in combinations(support,2)
                      if pair != (0,d)), key=lambda pair: pair[1]-pair[0])
    for u in [t, t+1]:
        if 2*(u+1) > (n+7)//4+2:
            continue
        for r in range(1,min(u,max(2,d-1) if len(support)>3 else u)+1):
            for extra in combinations_with_replacement(special, r):
                pairs = extra+((0,d),)*(u-r)
                bits = 1
                for x,y in pairs:
                    bits = bits<<x | bits<<y
                lo = 0
                while bits:
                    offset = (bits & -bits).bit_length()-1
                    lo += offset
                    bits >>= offset
                    width = (bits ^ (bits+1)).bit_length()-2
                    if 4*(width+1) > n and verify_reserve(n,support,pairs,lo,lo+width):
                        return pairs, lo, lo+width
                    bits >>= width+1
                    lo += width+1
    return None


def forced_grid(n, length, support):
    sums = {0}
    for _ in range(length-1):
        sums = {(x+y)%(n*n) for x in sums for y in support}
    grid = [set() for _ in range(n)]
    for x in sums:
        for y in sums:
            for z in support:
                grid[(x-y+z)%n].add((x-y+z)%(n*n))
    return grid


@lru_cache(None)
def triple_floor(n, length, support):
    if len(support)!=3:
        return False
    grid = forced_grid(n,length,support)
    if any(not s for s in grid):
        return False
    t, m = (n+3)//8, (n+7)//4+1
    P = max(n+2*t+1,2*n-t*(sum(len(s)==1 for s in grid)-3))
    _,x,y = support
    # A composition (n-i-j,i,j) fixes the necessary common lift value.
    zero = [(n-i-j,i,j,(i*x+j*y)%(n*n)) for i in range(n+1)
            for j in range(n-i+1) if (i*x+j*y)%n==0]
    for A in range(t+1,n-m+1):
        for B in range(t+1,n-m+1):
            C = P-A-B
            if not t+1<=C<=n-m:
                continue
            values = {z for a,b,c,z in zero if a<=A and b<=B and c<=C}
            if len(values)<2 and all((n*x)%(n*n) not in values for x in support):
                return False
    return True


def nonunit_bounds(n):
    t, m, R = (n+3)//8, (n+7)//4+1, n//3
    return (n%3==0 and t+1<=R//2 and R-2*(t+1)<=t+1
            and 2*(m+2*t+1)>n and 24*(R-t-1)<=5*n
            and all(f+2*n//f-2<n-2*(R-t-1) for f in divisors(n) if 5<=f<n))


def check_n(n):
    t, m = (n+3)//8, (n+7)//4+1
    p = min(f for f in divisors(n) if f>1)
    length = min(t+1,(m+1)//2,(n-2*n//p-p+2)//2)
    if n in (15,21):
        # Four-block argument for a dominant class modulo 3.
        length = t+1
    assert length==t+1
    counts = Counter()
    failures = set()
    for support in enumerate_heavy(n,length):
        first = next(charts(n,support),None)
        if first is None:
            if triple_floor(n,length,support):
                counts["floor"] += 1
            elif n<=33 and prune(n,length,support):
                counts["prune"] +=1
            else:
                failures.add(support)
            continue
        e, co = first
        co = min(co,tuple(co[-1]-x for x in reversed(co)))
        if e==3 and co==(0,1,2) and nonunit_bounds(n):
            counts["nonunit"] += 1
        elif e==1 and witness(n,co):
            counts["reserve"] += 1
        elif e==1 and length==t+1 and co==(0,1,2) and consecutive(n):
            counts["gap"] +=1
        elif n<=33 and e==1 and prune(n,length,co):
            counts["prune"] +=1
        elif e==1 and length>=t+1 and len(co)==3 and capacity(n,co):
            counts["capacity"] += 1
        else:
            failures.add((e,co))
    print(n,dict(counts),"failures",len(failures),sorted(failures,key=str)[:8],flush=True)
    return failures


if __name__ == "__main__":
    import sys
    cases = list(map(int,sys.argv[1:])) or [n for n in range(15,117,2) if odd_composite(n)]
    failed = [n for n in cases if check_n(n)]
    if failed:
        raise SystemExit(f"Unfinished: {failed}")
