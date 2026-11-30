#!/usr/bin/env python3
"""Independent exact CRT-floor versus direct-depth checks; finite HL calibration.
Standard library only. Does not reproduce historical large histograms.
The two routes verify arithmetic counting for a shared prime list, window,
and obstruction model, not independent validity of that model.
Checks remain active under python -O. Calibration uses rounded v14 ratios.
"""
from itertools import combinations
from math import isqrt, prod, comb, log, exp
import csv, json
from pathlib import Path
OUT=Path(__file__).resolve().parent

def primes(n):
    return [p for p in range(2,n+1) if all(p%d for d in range(2,isqrt(p)+1))]

def check(N,y):
    z=isqrt(N); lo,hi=z+1,N-z-1
    ps=primes(z); small=[p for p in ps if p<=y]; rest=[p for p in ps if p>y]
    Q=prod(small); roots=lambda p: sorted({0,N%p})
    allowed=[a for a in range(Q) if all(a%p not in roots(p) for p in small)]
    xs=[x for x in range(lo,hi+1) if all(x%p and (N-x)%p for p in small)]
    depth=[sum(x%p==0 or (N-x)%p==0 for p in rest) for x in xs]
    direct=[sum(comb(t,j) for t in depth) for j in range(3)]
    def crt_count(subset):
        d=1; rr=[0]
        for p in subset:
            inv=pow(d,-1,p)
            rr=[a+d*((b-a)*inv%p) for a in rr for b in roots(p)]
            d*=p
        inv=pow(Q,-1,d) if d>1 else 0; m=Q*d
        return sum((hi-r)//m-(lo-1-r)//m for a in allowed for b in rr
                   for r in [a+Q*((b-a)*inv%d)])
    moments=[0,0,0]; checked=0; selected={}
    for j in range(3):
        for subset in combinations(rest,j):
            a=crt_count(subset)
            if subset in [(),(17,),(17,19),(23,29)]:
                b=sum(all(x%p==0 or (N-x)%p==0 for p in subset) for x in xs)
                if a != b:
                    raise RuntimeError(f"Intersection mismatch: N={N}, subset={subset}, CRT={a}, direct={b}")
                selected[str(prod(subset))]=a
            moments[j]+=a; checked+=1
    if moments != direct:
        raise RuntimeError(f"Moment mismatch: N={N}, CRT={moments}, direct={direct}")
    return dict(N=N,y=y,z=z,divisors_evaluated=checked,CRT_moments=moments,direct_moments=direct,selected_intersections=selected,status='PASS')

def simpson(f,a,b,tol=1e-13):
    def rec(a,b,fa,fc,fb,S,tol,depth):
        c=(a+b)/2; l=(a+c)/2; r=(c+b)/2; fl,fr=f(l),f(r)
        L=(c-a)*(fa+4*fl+fc)/6; R=(b-c)*(fc+4*fr+fb)/6
        if depth==0 or abs(L+R-S)<15*tol: return L+R+(L+R-S)/15
        return rec(a,c,fa,fl,fc,L,tol/2,depth-1)+rec(c,b,fc,fr,fb,R,tol/2,depth-1)
    c=(a+b)/2; fa,fc,fb=f(a),f(c),f(b)
    return rec(a,b,fa,fc,fb,(b-a)*(fa+4*fc+fb)/6,tol,40)

def calibration():
    rows=[]; c=exp(2*0.5772156649015329)/4
    for N,obs in [(1000000,.9354),(10000000,.9096),(10000006,.9107),(30000002,.9029),(100000000,.8929),(200000000,.8869),(200000002,.8881)]:
        pred=2*c*log(N)**2*simpson(lambda u:1/(log(N*u)*log(N*(1-u))),isqrt(N)/N,.5)
        rows.append(dict(N=N,predicted=pred,observed_v14=obs,observed_minus_predicted=obs-pred))
    return rows

if __name__=='__main__':
    checks=[check(N,13) for N in (100002,200004)]
    (OUT/'crt_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    rows=calibration()
    with (OUT/'calibration.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps(checks,indent=2));print('Calibration:',rows)
