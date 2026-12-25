"""Check the compressed proof index without importing any search or proof module.

This checks the finite conclusions of the lemmas, not the proofs of the lemmas.
Use Python 3.12 with assertions enabled. Optional arguments restrict the moduli.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from math import gcd, isqrt
import gzip
import json
import argparse


def universe(n,T):
    """Construct short sums using minimum lengths, padding with zero as needed."""
    q=n*n
    def put(old,x):
        new=old.copy()
        for y,L in old.values():
            z=y
            for k in range(L+1,T+1):
                z=(z+x)%q
                i=z%n
                if i in new:
                    a,b=new[i]
                    if a!=z:
                        return None
                    if k>=b:
                        continue
                new[i]=(z,k)
        return new
    def extend(s,state,options):
        # Compute all viable one-point extensions afresh at the current node.
        nxt=[]
        for x in options:
            child=put(state,x)
            if child is not None:
                nxt.append((x,child))
        opts=[x for x,_ in nxt]
        for i,(x,child) in enumerate(nxt):
            yield s+(x,)
            yield from extend(s+(x,),child,opts[i+1:])
    for g in range(1,q):
        if q%g or not g%n:
            continue
        start=put({0:(0,0)},g)
        if start:
            yield from extend((0,g),start,(x for x in range(1,q) if x%n not in (0,g%n)))


def options(n,t,c):
    """Get F by subtracting the previous sumset from the next."""
    S={0}
    for _ in range(t):
        S={(x+y)%(n*n) for x in S for y in c}
    U={(x+y)%(n*n) for x in S for y in c}
    F=[set() for _ in range(n)]
    for x in U:
        for y in S:
            F[(x-y)%n].add((x-y)%(n*n))
    for x in c:
        assert F[x%n]=={x}
    return [sorted(row) if row else list(range(i,n*n,n)) for i,row in enumerate(F)
            if len(row)<=1 and row.isdisjoint(c)]


def verify_positions(n,t,c,tag):
    """Use a packed generating polynomial. No recursion code from the producer."""
    H=(3*n-8)//4
    T=t+1
    groups=options(n,t,c)
    if tag!="free":
        assert all(len(group)==1 for group in groups)
    # For even n, unrestricted short-sum comparisons beyond t require two
    # heavy classes per parity, or that all positions are heavy.
    L=T if n%2 or min(sum(x%2==p for x in c) for p in (0,1))>=2 or not groups else t
    Q=n*n
    row=(1<<Q)-1
    full=(1<<((n+1)*Q))-1
    tile=full//row
    multiples=row//((1<<n)-1)
    bad=sum(1<<(x*n%Q) for x in c)
    def add(R,x):
        # Multiply by (1+u X^x), reducing X^Q=1, u^(n+1)=0.
        keep=((1<<(Q-x))-1)*tile
        return R | (((R&keep)<<(Q+x) | (R&~keep)<<x)&full)
    def invalid(R):
        z=(R>>(n*Q))&multiples
        if z&bad or z&(z-1):
            return True
        v=(R>>(L*Q))&row
        size=v.bit_count()
        if size>n:
            return True
        step=n
        while step<Q:
            v|=v>>step
            step*=2
        return (v&((1<<n)-1)).bit_count()!=size
    # Impossibility is hereditary under adding positions. At a node enumerate
    # the complete legal prefix of multiplicities of each unused residue.
    def outside(R,need,remaining):
        assert need>0, (n,c,"surviving profile")
        branches=[]
        for group in remaining:
            legal=[]
            for x in group:
                P=R
                for r in range(1,min(need,t)+1):
                    P=add(P,x)
                    if invalid(P):
                        break
                    legal.append((r,P))
            if legal:
                branches.append((max(j for j,_ in legal),group,legal))
        available=sum(z[0] for z in branches)
        if available<need:
            return
        branches.sort(key=lambda z:z[0])
        for i,(cap,group,items) in enumerate(branches):
            if available<need:
                return
            available-=cap
            for r,P in items:
                if r+available>=need:
                    outside(P,need-r,[g for _,g,_ in branches[i+1:]])
    R=1
    for x in c:
        for _ in range(T):
            R=add(R,x)
    if invalid(R):
        return
    C=len(c)
    lower=max(n+(C-1)*t+1,C*T,2*n-t*len(groups))
    def heavy(P,i,total):
        if i==C:
            outside(P,2*n-total,groups)
            return
        for r in range(min(H-T,2*n-total)+1):
            if r:
                P=add(P,c[i])
                if invalid(P):
                    return
            if total+r+(C-i-1)*(H-T)>=lower:
                heavy(P,i+1,total+r)
    heavy(R,0,C*T)


def verify_triple(n,t,c,tag):
    # Direct table of attainable n-term multiples, indexed by upper bounds.
    assert len(c)==3 and c[0]==0
    _,x,y=c
    H=(3*n-8)//4
    T=t+1
    groups=options(n,t,c)
    assert all(len(g)==1 for g in groups)
    ext=[g[0] for g in groups]
    min_total=max(n+2*t+1,2*n-len(ext)*t)
    forbidden={n*v%(n*n) for v in c}
    @lru_cache(None)
    def hits(k,w):
        out=[]
        for j in range(k+1):
            for b in range(k-j+1):
                s=w+j*x+b*y
                if s%n==0:
                    out.append((k-j-b,j,b,s%(n*n)))
        return out
    def possible(k,w):
        return {z for i,j,b,z in hits(k,w%(n*n)) if i<=A and j<=B and b<=C}
    def fails(z):
        return len(z)>1 or not z.isdisjoint(forbidden)
    for A in range(T,H+1):
        for B in range(T,H+1):
            high=min_total if tag=="floor" else 2*n
            for C in range(max(T,min_total-A-B),min(H,high-A-B)+1):
                base=possible(n,0)
                if fails(base):
                    break
                assert tag!="floor",(n,c,A,B,C)
                room={}
                for v in ext:
                    Z=base.copy()
                    for i in range(1,t+1):
                        Z|=possible(n-i,i*v)
                        if fails(Z) or (i>=2 and n*v%(n*n) in Z):
                            break
                        room[v]=i
                bound=sum(room.values())
                target=2*n-A-B-C
                if bound>=target:
                    # A matching of forbidden pairs of positive counts yields
                    # a valid deduction for each pair whose joint cap falls.
                    savings=[]
                    for v,a in room.items():
                        for w,b in room.items():
                            if v>=w:
                                continue
                            cap=max(a,b)
                            for i in range(1,a+1):
                                for j in range(1,b+1):
                                    if i+j>cap and not fails(base|possible(n-i-j,i*v+j*w)):
                                        cap=i+j
                            if a+b>cap:
                                savings.append((a+b-cap,v,w))
                    def match(edges,needed):
                        if needed<=0:
                            return ()
                        if not edges or sum(x[0] for x in edges)<needed:
                            return None
                        x=edges[0][1]
                        for val,v,w in edges:
                            if x not in (v,w):
                                continue
                            rest=[z for z in edges if v not in z[1:] and w not in z[1:]]
                            witness=match(rest,needed-val)
                            if witness is not None:
                                return ((val,v,w),)+witness
                        return match([z for z in edges if x not in z[1:]],needed)
                    pairs=match(sorted(savings,reverse=True),bound-target+1)
                    if pairs:
                        bound-=sum(z[0] for z in pairs)
                assert bound<target,(n,c,A,B,C,bound,target)


@lru_cache(None)
def rectangle(n,t,u,w,B,H,span):
    """The connected intervals from the two outside segments.

    span=2 allows the zero corner alone (all of 0,1,2 are heavy).
    """
    assert 4*B>=n and B<=w+2 and n+2*t+1-2*u>n-u
    assert w+2*(n-u)-H-2*t>=n+1
    bound=n-2*t-1
    for a in range(bound+1):
        for b in range(min(a,bound-a)+1):
            def W(i,j):
                def lower(size,r,cap):
                    return max(0,2*min(r,size-r)-cap+int(2*r!=size))
                return (w+lower(a,i,t)+lower(b,j,t)
                        +lower(2*(n-u)-a-b,n-u-i-j,H))
            x,y=a//2,b//2
            assert min(W(x,y),W(x+(a>0),y),W(x,y+(b>0)))>=n-1
            # Check a sufficient six-interval path by its actual lower bounds.
            if a>=6:
                width=min(W(k,y) for k in range(x-2,x+4))
                if width>=n-B-1 and width+5*B>=2*n-1:
                    continue
            # Any path in this component comprises overlapping or touching
            # integer intervals, regardless of the sign of the two corrections.
            region={(x,y)}
            todo=[(x,y)]
            for i,j in todo:
                for p,q in ((i,j-1),(i,j+1),(i+1,j),(i-1,j)):
                    if (p,q) not in region and 0<=p<=a and 0<=q<=b and W(p,q)>=n-B-1:
                        region.add((p,q))
                        todo.append((p,q))
            if (0,0) in region and (span==2 or {(a,b),(0,b),(a,0)}<=region):
                continue
            for direction in (1,-1):
                # Take a pair whose two moves have the same effect on the
                # left endpoint. The path connecting them need not be monotone.
                assert any((i-p)*(j-q)*direction>=0 and
                           B*(abs(i-p)+abs(j-q))+min(W(i,j),W(p,q))>=2*n-1
                           for i,j in region for p,q in region),(n,a,b,B,w)


def ends(n,c,t,u,used,lo,hi,H):
    # Construct the closest admissible N entries on the selected side.
    for j in set(range(c[-1]+1))-set(c):
        for sign in (1,-1):
            slots=n-u
            value=hi if sign==1 else lo
            z=j
            while slots:
                z+=sign
                take=min(slots,H-used[z] if z in c else t)
                value+=take*z
                slots-=take
            assert sign*(value-n*(j+sign))>=0,(n,c,j,sign,lo,hi)


def verify_rule(n,tag,e,c,proof):
    t,H=(n+3)//8,(3*n-8)//4
    m,T=n-H,t+1
    assert c[0]==0 and len(c)==len(set(c))>=3
    if tag in {"floor","capacity","prune","free"}:
        assert e==1 and proof is None
        if tag in {"prune","free"}:
            verify_positions(n,t,c,tag)
        else:
            verify_triple(n,t,c,tag)
        return
    assert list(c)==sorted(c) and c[-1]<=8 and gcd(*c)==1
    if e==3:
        assert c==(0,1,2) and n%3==0
        assert tag==("nonunit" if n%2 else "index3")
        R=n//3
        v=R-T
        assert 2*T<=R and R-2*T<=T and 2*(m+2*t+1)>n and 24*v<=5*n
        if n%2:
            assert all(f+2*n//f-2<n-2*v for f in range(5,n) if not n%f)
        else:
            assert R-2*T<T and n-2*v>n//2+2
        return
    assert e in (1,2) and (e==1 or n%2==0)
    if tag=="reserve":
        assert e==1
        pairs,lo,hi=proof
        assert all(len(p)==2 and set(p)<=set(c) for p in pairs)
        used=Counter(x for p in pairs for x in p)
        u,w=len(pairs),hi-lo
        assert max(used.values())<=t and u in (t,t+1)
        if n%2:
            assert 2*(u+1)<=m+1
            assert all(2*(u+1)<=n-f-2*n//f+2 for f in range(2,n) if not n%f)
        else:
            assert u==t
        assert 4*(w+1)>n and w>=c[-1]
        S={0}
        for p in pairs:
            S={v+x for v in S for x in p}
        assert set(range(lo,hi+1))<=S
        rectangle(n,t,u,w,w+1,H,0)
        ends(n,c,t,u,used,lo,hi,H)
        return
    assert proof is None
    if tag in {"unit3","parity3"}:
        assert n>=40 and n%2==0 and c==(0,1,2)
        assert e==(1 if tag=="unit3" else 2)
        u=t+int(n>8*t)
        w=2*t-1+int(u>t)
        assert 2*(u+1)<=m+1+int(u>t) and n-2*(u+1)>=n//2+2
        assert all(f+2*n//f-2<=n-2*(u+1) for f in range(4,n) if not n%f)
        assert m+2*t+1-2*(u+1)>1 and 2*t-2>0
        B=w+1
    elif tag in {"gap","parity"}:
        assert c==(0,1,2) and e==(1 if tag=="gap" else 2)
        u,w,B=t,2*t-1,2*t+1
        if t>=2:
            H-=1
    else:
        assert tag in {"unit4","parity4"} and c in ((0,1,3),(0,1,2,3))
        assert n%2==0 and e==(1 if tag=="unit4" else 2)
        assert t>=2
        u=t
        if n<40:
            w,B=3*t-3,3*t-1
            ends(n,c,t,u,Counter({0:t-1,1:2,3:t-1}),1,3*t-2,H)
        else:
            assert e==2
            w,B=3*t-4,3*t-3
    if e==1:
        rectangle(n,t,u,w,B,H,c[-1])
    else:
        assert 4*B>=n and w+2*(n-u)-H-t-2>=n


def check(n,rules,rows):
    t=(n+3)//8
    T=t+1
    m=(n+7)//4+1
    if n%2==0:
        assert 2*T<=m and (n//2%T or n==6*T)
        for d in range(2,n):
            if n%d:
                continue
            assert n-2*T>d-2 and d+n//d<n-2*T+3 and n-T-n//d>d-2
            if d>2 and d+2*n//d-2>n-2*T:
                assert (d==3 and n==6*T) or (d==n//2 and 2*(n-m)<2*(n-T)-d+2)
    elif n not in (15,21):
        assert 2*T<=m+1 and all(2*T<=n-f-2*n//f+2 for f in range(2,n) if not n%f)
    expected=set(universe(n,T))
    used=set()
    counts=Counter()
    for s,key,a,z in rows:
        expected.remove(tuple(s))
        assert 0<=key<len(rules)
        tag,e,c,proof=rules[key]
        assert gcd(z,n)==e and len(s)==len(c) and set(s)=={(a+z*x)%(n*n) for x in c}
        counts[tag]+=1
        used.add(key)
    assert not expected and len(used)==len(rules)
    for tag,e,c,proof in rules:
        verify_rule(n,tag,e,tuple(c),proof)
    return counts


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    cli=argparse.ArgumentParser()
    cli.add_argument("--primes",action="store_true")
    cli.add_argument("moduli",type=int,nargs="*")
    args=cli.parse_args()
    all_cases=set(range(10,126,2))|{n for n in range(15,116,2)
                                    if any(n%p==0 for p in range(3,isqrt(n)+1))}
    if args.primes:
        all_cases=set(range(11,117,2))-all_cases
    selected=set(args.moduli) or all_cases
    assert selected<=all_cases
    done=set()
    totals=Counter()
    name="sun_primes.jsonl.gz" if args.primes else "sun_supports.jsonl.gz"
    with gzip.open(Path(__file__).with_name(name)) as f:
        for line in f:
            n,rules,rows=json.loads(line)
            assert n in all_cases and n not in done
            done.add(n)
            if n in selected:
                totals.update(check(n,rules,rows))
                print(n,len(rows),"OK",flush=True)
    assert done==all_cases
    if selected==all_cases:
        assert sum(totals.values())==(20523 if args.primes else 139079)
    print(len(selected),"moduli,",sum(totals.values()),"records",dict(totals))


if __name__=="__main__":
    main()
