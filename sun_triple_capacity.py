"""Necessary capacity tests for a triple of heavy classes."""
from functools import lru_cache


def forced_positions(n, support, t):
    sums = {0}
    for _ in range(t):
        sums = {x+y for x in sums for y in support}
    diff = {x-y for x in sums for y in sums}
    forced = [set() for _ in range(n)]
    for y in support:
        for z in diff:
            forced[(y+z)%n].add(y+z)
    if any(not s for s in forced) or (2*t+1)*max(support) >= n*n:
        return None
    return sorted(next(iter(s)) for s in forced if len(s)==1)


def possible_j(n, x, d, inv, A, B, C, N, w):
    for j in range(-(-w//n), (w+d*N)//n+1):
        L = j*n-w
        low = max(0, -((x*B-L)//d), -((x*N-L)//(d-x)))
        high = min(C,L//d,(L-x*(N-A))//(d-x))
        if low+(L*inv-low)%x <= high:
            yield j


@lru_cache(None)
def capacity(n, support):
    t, m = (n+3)//8, (n+7)//4+1
    allowed = forced_positions(n, support, t)
    if allowed is None or not set(support) <= set(allowed):
        return False
    _, x, d = support
    others = sorted(set(allowed)-set(support))
    if max(allowed)-min(allowed) >= n:
        return False
    inv = pow(d,-1,x)
    def js(N,w):
        return possible_j(n,x,d,inv,A,B,C,N,w)
    for A in range(t+1,n-m+1):
        for B in range(t+1,n-m+1):
            for C in range(max(t+1,n+2*t+1-A-B,2*n-A-B-len(others)*t),
                           min(2*n-A-B,n-m)+1):
                base = set(js(n,0))
                if len(base)>1 or base.intersection(support):
                    break
                caps = {}
                for y in others:
                    known = base.copy()
                    caps[y] = 0
                    for r in range(1,t+1):
                        known.update(js(n-r,r*y))
                        if len(known)>1 or known.intersection(support) or (r>=2 and y in known):
                            break
                        caps[y] = r
                need = 2*n-A-B-C
                if sum(caps.values())>=need:
                    # Partition into disjoint pairs with joint upper bounds.
                    pool = sorted((v,y) for y,v in caps.items() if v)
                    bound = sum(caps.values())
                    while len(pool)>=2 and bound>=need:
                        u,y = pool.pop()
                        saving, idx = 0,0
                        for i,(v,z) in enumerate(pool):
                            best = max(u,v)
                            for a in range(1,u+1):
                                for b in range(1,v+1):
                                    if a+b<=best:
                                        continue
                                    known = base.union(js(n-a-b,a*y+b*z))
                                    if len(known)>1 or known.intersection(support):
                                        continue
                                    best = a+b
                            if u+v-best>saving:
                                saving,idx = u+v-best,i
                        if saving:
                            bound -= saving
                            pool.pop(idx)
                    if bound>=need:
                        return False
    return True


if __name__ == "__main__":
    cases = [(45,(0,1,6)),(51,(0,1,6)),(51,(0,1,7)),(51,(0,2,7)),
             (55,(0,1,6)),(55,(0,2,7)),(57,(0,1,7)),(57,(0,2,7)),
             (57,(0,3,8)),(65,(0,1,7)),(65,(0,3,8))]
    for n,s in cases:
        print(n,s,capacity(n,s),flush=True)
