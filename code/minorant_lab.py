#!/usr/bin/env python3
"""Minorant Lab (Paper V v16 reproducibility release): exact integer certificates and rational CRT diagnostics."""
import argparse, csv, json, math
from functools import lru_cache
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import numpy as np

@lru_cache(maxsize=256)
def primes(z):
    a=bytearray(b'\1')*(z+1); a[:2]=b'\0\0'
    for p in range(2,math.isqrt(z)+1):
        if a[p]: a[p*p::p]=b'\0'*((z-p*p)//p+1)
    return tuple(i for i in range(2,z+1) if a[i])

def parameters(N,y):
    z=math.isqrt(N); lo=z+1; hi=N-z-1
    if N<8 or N%2 or not 2<=y<=z or hi<lo: raise ValueError('Require even N, nonempty interior, 2 <= y <= isqrt(N)')
    return z,lo,hi

def histogram(N,y):
    z,lo,hi=parameters(N,y); H=hi-lo+1
    keep=np.ones(H,dtype=bool); depth=np.zeros(H,dtype=np.int32)
    for p in primes(z):
        for r in sorted({0,N%p}):
            start=(r-lo)%p
            if p<=y: keep[start::p]=False
            else: depth[start::p]+=1
    return [int(v) for v in np.bincount(depth[keep])] if keep.any() else []

def moments(h,K):
    return [sum(n*math.comb(t,j) for t,n in enumerate(h) if t>=j) for j in range(K+1)]

def reference(N,y,K):
    z=math.isqrt(N); ps=[p for p in primes(z) if p>y]; qs=[F(1 if N%p==0 else 2,p) for p in ps]
    e=[F(1)]+[F(0)]*K; pi0=F(1)
    for q in qs:
        pi0*=1-q
        for j in range(K,0,-1): e[j]+=q*e[j-1]
    return sum(qs,F(0)),pi0,e

def diagnostics(N,y,degrees=(1,3,5,7)):
    h=histogram(N,y); A=sum(h); z=math.isqrt(N)
    if not A: raise ValueError('Empty exact layer')
    lam,pi0,_=reference(N,y,0)
    # smallest positive odd K with K+1 >= 4 lambda (exact rational comparison)
    kref=max(1,2*math.ceil(2*lam)-1)
    ks=sorted(set(degrees)|{kref}); Kmax=max(ks)+1
    M=moments(h,Kmax); _,_,e=reference(N,y,Kmax)
    rows=[]
    kmin=next((k for k in range(1,len(h)+2,2) if sum((-1)**j*v for j,v in enumerate(moments(h,k)))>0),None)
    for K in ks:
        L=sum((-1)**j*M[j] for j in range(K+1)); S=sum((-1)**j*e[j] for j in range(K+1)); D=F(L,A)-S
        if not (L<=h[0] and 0<=pi0-S<=e[K+1]):
            raise RuntimeError(f"Certificate/reference invariant failed: N={N}, y={y}, K={K}")
        rows.append(dict(N=N,z=z,y=y,K=K,K_reference=kref,K_min=kmin,base_survivor_count=A,actual_survivor_count=h[0],max_depth=len(h)-1,lower_sum=L,certified=int(L>0),lambda_y=float(lam),pi0=float(pi0),S_K=float(S),D_K=float(D),rho=float(D/pi0),finite_threshold=float(-S/pi0),reference_relative_gap=float((pi0-S)/pi0),harmful_error_ratio=float(sum(abs(F(M[j],A)-e[j]) for j in range(1,K+1))/pi0),actual_binomial_moments=';'.join(map(str,M[:K+1])),reference_binomial_moments_exact=';'.join(map(str,e[:K+1]))))
    return h,rows

def crt_extend(rs,m,p,res):
    inv=pow(m,-1,p)
    return [r+m*((a-r)*inv%p) for r in rs for a in res]

def crt_moments(N,y,K,max_terms=2_000_000):
    """Independent, histogram-free CRT floor counts; small instances only."""
    z,lo,hi=parameters(N,y); small=[p for p in primes(z) if p<=y]; rest=[p for p in primes(z) if p>y]
    r0=[0]; Q=1
    for p in small:
        allowed=[a for a in range(p) if a not in {0,N%p}]
        if len(r0)*len(allowed)>max_terms: raise ValueError('CRT exact-layer residue budget exceeded')
        r0=crt_extend(r0,Q,p,allowed); Q*=p
    budget=sum(math.comb(len(rest),j)*2**j*len(r0) for j in range(min(K,len(rest))+1))
    if budget>max_terms: raise ValueError('CRT enumeration budget exceeded')
    M=[]
    for j in range(K+1):
        total=0
        for S in combinations(rest,j):
            rs=r0; mod=Q
            for p in S:
                rs=crt_extend(rs,mod,p,sorted({0,N%p})); mod*=p
            total+=sum((hi-r)//mod-(lo-1-r)//mod for r in rs)
        M.append(total)
    return M

def write_csv(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

BATCH_FIELDS = 'N,z,y,lo,hi,M,small_prime_count,residual_prime_count,base_survivor_count,actual_survivor_count,max_residual_depth,bonf_K_1,bonf_K_3,bonf_K_5,bonf_K_7'.split(',')

def batch_row(N,y):
    z,lo,hi=parameters(N,y); h=histogram(N,y); M=moments(h,7); ps=primes(z); nsmall=sum(p<=y for p in ps)
    return [N,z,y,lo,hi,hi-lo+1,nsmall,len(ps)-nsmall,sum(h),h[0] if h else 0,len(h)-1 if h else 0,*[sum((-1)**j*M[j] for j in range(k+1)) for k in (1,3,5,7)]]

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('single'); s.add_argument('N',type=int); s.add_argument('y',type=int); s.add_argument('--degrees',nargs='+',type=int,default=[1,3,5,7]); s.add_argument('--out',type=Path)
    s=sub.add_parser('sample'); s.add_argument('--start',type=int,required=True); s.add_argument('--stop',type=int,required=True); s.add_argument('--step',type=int,default=2); s.add_argument('--splits',nargs='+',default=['13','31','log','loglog']); s.add_argument('--out',type=Path,required=True)
    s=sub.add_parser('batch'); s.add_argument('--start',type=int,required=True); s.add_argument('--stop',type=int,required=True); s.add_argument('--step',type=int,default=2); s.add_argument('--y',type=int,required=True); s.add_argument('--out',type=Path,required=True)
    s=sub.add_parser('crt'); s.add_argument('N',type=int); s.add_argument('y',type=int); s.add_argument('K',type=int)
    a=p.parse_args()
    if a.cmd=='single':
        if any(k<1 or k%2==0 for k in a.degrees): p.error('degrees must be positive odd')
        h,rows=diagnostics(a.N,a.y,a.degrees); print('histogram:',h); print('lower sums:',[(r['K'],r['lower_sum']) for r in rows]);
        if a.out: write_csv(a.out,rows)
    elif a.cmd=='crt':
        if a.K<0: p.error('K must be nonnegative')
        try:
            M=crt_moments(a.N,a.y,a.K)
        except ValueError as exc:
            p.error(str(exc))
        print(json.dumps({'moments':M,'alternating_sum':sum((-1)**j*v for j,v in enumerate(M))}))
    elif a.cmd=='batch':
        if a.start%2 or a.stop%2 or a.step<=0 or a.step%2 or a.start>a.stop: p.error('even endpoints and positive even step required')
        with a.out.open('w',newline='') as f:
            w=csv.writer(f); w.writerow(BATCH_FIELDS)
            for N in range(a.start,a.stop+1,a.step):
                w.writerow(batch_row(N,a.y))
        print(f'wrote batch to {a.out}')
    else:
        if a.start%2 or a.stop%2 or a.step<=0 or a.step%2 or a.start>a.stop: p.error('even endpoints and positive even step required')
        rows=[]
        for N in range(a.start,a.stop+1,a.step):
            for split in a.splits:
                y=max(2,int(math.log(math.isqrt(N)))) if split=='log' else max(2,int(math.log(math.log(N)))) if split=='loglog' else int(split)
                _,r=diagnostics(N,y); rows.extend(dict(split_rule=split,**v) for v in r)
        write_csv(a.out,rows); print(f'wrote {len(rows)} rows')
if __name__=='__main__': main()
