"""Finite restrictions from actual positions, for small moduli of both parities."""
from functools import lru_cache


@lru_cache(None)
def prune(n, length, support, weak=False, free=False):
    from sun_heavy_supports import forced_grid
    grid = forced_grid(n,length,support)
    if not free and not all(grid):
        return False
    t, m = (n+3)//8, (n+7)//4+1
    mod = n*n
    mask = (1<<mod)-1
    zeros = mask//((1<<n)-1)
    forbidden = sum(1 << (n*x%mod) for x in support)
    outside = [next(iter(g)) for g in grid if len(g)==1 and not g.intersection(support)]
    if free:
        outside.extend(x for x in range(mod) if not grid[x%n])
    q = len(support)
    if weak:
        length-=1
    def shift(v,x):
        return ((v<<x)&mask)|(v>>(mod-x))
    def add(row,x):
        return [1]+[a | shift(b,x) for a,b in zip(row[1:],row)]
    def fails(row):
        v = row[-1]&zeros
        return bool(v&forbidden or v&(v-1))
    def small_ok(row):
        v=row[length]
        spots=0
        while v:
            spots |= v&((1<<n)-1)
            v >>= n
        return spots.bit_count()==row[length].bit_count()
    def max_out(row,arr,budget):
        if not budget:
            return 0
        best=0
        for i,x in enumerate(arr):
            child=row
            for r in range(1,min(t,budget)+1):
                child=add(child,x)
                if not small_ok(child):
                    break
                best=max(best,r+max_out(child,arr[i+1:],budget-r))
                if best>=budget:
                    return best
        return best
    def extend(row,arr,need):
        if not need:
            return True
        caps=[]
        for x in arr:
            v=row
            for r in range(1,t+1):
                v=add(v,x)
                if fails(v) or not small_ok(v):
                    break
                caps.append(x)
        if len(caps)<need:
            return False
        for i,x in enumerate(caps):
            if len(caps)-i<need:
                return False
            if i and caps[i-1]==x:
                continue
            child=row
            for j in range(i,len(caps)):
                if caps[j]!=x:
                    break
                child=add(child,x)
                if extend(child,[y for y in arr if y>x and y%n!=x%n],need-(j-i+1)):
                    return True
        return False
    base=[1]+[0]*n
    for x in support:
        for _ in range(t+1):
            base=add(base,x)
    if fails(base):
        return True
    P=max(n+(q-1)*t+1,q*(t+1),2*n-t*len({x%n for x in outside}))
    if len(outside)>5 and not weak and not free:
        P=2*n-max_out(base[:length+1],outside,2*n-P)
    def heavy(row,i,total):
        if i==q:
            return extend(row,sorted(outside),2*n-total)
        x=support[i]
        for r in range(min(2*n-total,n-m-t-1)+1):
            if r:
                row=add(row,x)
                if fails(row):
                    break
            if total+r+(q-i-1)*(n-m-t-1)<P:
                continue
            if heavy(row,i+1,total+r):
                return True
        return False
    return not heavy(base,0,q*(t+1))
