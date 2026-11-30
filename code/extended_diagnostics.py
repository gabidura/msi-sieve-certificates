#!/usr/bin/env python3
"""Memory-bounded large-N retrospective histograms and reference diagnostics."""
import argparse, csv
from fractions import Fraction as F
import numpy as np
from minorant_lab import primes, parameters, moments, reference, histogram

def segmented_histogram(N,y,block=2000000):
    z,lo,hi=parameters(N,y); ps=primes(z); counts=np.zeros(len(ps)+1,dtype=np.int64)
    for a in range(lo,hi+1,block):
        H=min(block,hi-a+1); keep=np.ones(H,dtype=bool); depth=np.zeros(H,dtype=np.int32)
        for p in ps:
            for r in {0,N%p}:
                start=(r-a)%p
                if p<=y: keep[start::p]=False
                else: depth[start::p]+=1
        h=np.bincount(depth[keep]); counts[:len(h)]+=h
    return np.trim_zeros(counts,'b').tolist()

def row(N,y,block):
    h=segmented_histogram(N,y,block); M=moments(h,5); lam,pi,e=reference(N,y,5)
    L=lambda k:sum((-1)**j*M[j] for j in range(k+1)); S=lambda k:sum((-1)**j*e[j] for j in range(k+1))
    return dict(N=N,y=y,exact_layer=M[0],N0=h[0],max_depth=len(h)-1,lambda_y=float(lam),L3=L(3),L5=L(5),S3=float(S(3)),S5=float(S(5)),pi0=float(pi),count_ratio=float(F(h[0],M[0])/pi))

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--inputs',nargs='+',type=int,default=[1000000,10000000,10000006,30000002,100000000,200000000,200000002]); p.add_argument('--y',type=int,default=31); p.add_argument('--block',type=int,default=2000000); p.add_argument('--out',required=True); a=p.parse_args()
    if a.block<=0: p.error('positive block required')
    if segmented_histogram(1000000,31,a.block)!=histogram(1000000,31):
        raise RuntimeError("Segmented histogram mismatch at N=1000000")
    with open(a.out,'w',newline='') as f:
        w=None
        for N in a.inputs:
            r=row(N,a.y,a.block)
            if w is None: w=csv.DictWriter(f,fieldnames=r); w.writeheader()
            w.writerow(r); f.flush(); print(r,flush=True)
if __name__=='__main__': main()
