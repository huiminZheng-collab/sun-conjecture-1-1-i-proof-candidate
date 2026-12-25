"""Produce a deterministic per-support proof index, using the working proof scripts."""
import gzip
import json
from ast import literal_eval
from collections import Counter
from math import gcd, isqrt
from pathlib import Path

from sun_even_low import canonical, test
from sun_even_supports import basic, route
from sun_heavy_supports import (enumerate_heavy, charts, witness, consecutive,
                                nonunit_bounds, prune, triple_floor, capacity)

ROOT = Path(__file__).resolve().parent


def classify(n, original):
    T = (n+3)//8+1
    s = canonical(n,original) if not n%2 and n<40 else original
    chart = next(charts(n,s),None)
    if chart:
        e,c = chart
        c = min(c,tuple(c[-1]-x for x in reversed(c)))
    if not n%2 and n<40:
        tag = test(n,s)
        if tag in ("prune","free","floor"):
            return tag,1,s
        if not tag:
            raise ValueError((n,s))
        return tag,e,c
    if not chart:
        if triple_floor(n,T,s):
            return "floor",1,s
        if prune(n,T,s):
            return "prune",1,s
    elif not n%2:
        tag = route(n,e,c)
        if tag:
            return tag,e,c
    elif e==3 and c==(0,1,2) and nonunit_bounds(n):
        return "nonunit",e,c
    elif e==1:
        if witness(n,c):
            return "reserve",e,c
        if c==(0,1,2) and consecutive(n):
            return "gap",e,c
        if n<=33 and prune(n,T,c):
            return "prune",e,c
        if len(c)==3 and capacity(n,c):
            return "capacity",e,c
        if n in (11,41) and prune(n,T,c,free=True):
            return "free",e,c
    if n==11 and prune(n,T,s,free=True):
        return "free",1,s
    raise ValueError((n,s,chart))


def affine(n,s,e,c):
    if e==1 and s==c:
        return 0,1
    q=n*n
    d=min(c[1:],key=lambda x:gcd(x,q))
    g=gcd(d,q)
    inv=pow(d//g,-1,q//g)
    for a in s:
        for b in s:
            if a==b or (b-a)%g:
                continue
            for z in range((b-a)//g*inv%(q//g),q,q//g):
                if gcd(n,z)==e and {(a+i*z)%q for i in c}==set(s):
                    return a,z
    raise ValueError((n,s,e,c))


def generate(n):
    if n%2==0 and n>=40:
        basic(n)
    keys, rules, rows, counts = {}, [], [], Counter()
    for s in enumerate_heavy(n,(n+3)//8+1):
        tag,e,c=key=classify(n,s)
        counts[tag]+=1
        if key not in keys:
            keys[key]=len(rules)
            proof=witness(n,c) if tag=="reserve" else None
            rules.append([tag,e,c,proof])
        rows.append([s,keys[key],*affine(n,s,e,c)])
    return [n,rules,rows],counts


def main(primes=False):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    dest=ROOT/("sun_primes.jsonl.gz" if primes else "sun_supports.jsonl.gz")
    temp=dest.with_suffix(".pending")
    with temp.open("wb") as out, gzip.GzipFile(filename="",fileobj=out,mode="wb",mtime=0) as z:
        if primes:
            for n in range(11,117,2):
                if any(n%d==0 for d in range(2,isqrt(n)+1)):
                    continue
                block,counts=generate(n)
                z.write((json.dumps(block,separators=(",",":"))+"\n").encode())
                print(n,len(block[1]),len(block[2]),dict(counts),flush=True)
        for name in (() if primes else ("sun_even_10_38","sun_even_40_124","sun_odd_check")):
            for line in (ROOT/(name+".txt")).read_text(encoding="utf8").splitlines():
                n=int(line.split()[0])
                block,counts=generate(n)
                assert counts==literal_eval(line[line.index("{"):line.index("}")+1]), (n,counts)
                z.write((json.dumps(block,separators=(",",":"))+"\n").encode())
                print(n,len(block[1]),len(block[2]),flush=True)
    temp.replace(dest)


if __name__=="__main__":
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument("--primes",action="store_true")
    main(cli.parse_args().primes)
