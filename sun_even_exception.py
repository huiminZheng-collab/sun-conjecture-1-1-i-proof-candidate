"""The two heavy classes exhausting one parity, n = 6T, T=2,...,5."""
from itertools import product
from sun_composite_exact import bounded, prime_powers, solvable_locally


def check(T):
    n=6*T
    cap=(3*n-8)//4
    cnt=0
    for X,Y,Z in product(range(1,n,6),range(3,n,6),range(5,n,6)):
        for A,B,C in bounded(10*T,(cap,)*3):
            if (X*A+Y*B+Z*C)%n:
                continue
            cnt+=1
            equations=[]
            values=(0,6,X,Y,Z)
            for w in bounded(n,(T,T,A,B,C)):
                total=sum(a*b for a,b in zip(values,w))
                if total%n==0:
                    equations.append((*w,1,-total//n))
                    if len(equations)%12==0 and any(
                            not solvable_locally(equations,p,r) for p,r in prime_powers(n)):
                        break
            else:
                if all(solvable_locally(equations,p,r) for p,r in prime_powers(n)):
                    raise ValueError((n,X,Y,Z,A,B,C))
    return cnt


if __name__=="__main__":
    for T in range(2,6):
        print(6*T,check(T),"profiles rejected",flush=True)
