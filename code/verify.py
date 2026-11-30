#!/usr/bin/env python3
"""Audit archived rows and replay a residue-stratified sample plus extremal cases."""
import argparse, csv, hashlib, json, math, os, platform, sys, time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
import numpy as np
from minorant_lab import BATCH_FIELDS, batch_row, primes, histogram, moments, crt_moments
ROOT=Path(__file__).resolve().parents[1]
DEGREES=(1,3,5,7)
START, STOP, MOD, SEED=100000,1000000,30030,20261128
TARGETS={100094,101384,121260,668610,990990}

def require(condition, message):
    if not condition: raise RuntimeError(message)

def digest(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def environment():
    return dict(python=sys.version, numpy=np.__version__, platform=platform.platform(), processor=platform.processor(), machine=platform.machine(), logical_cpus=os.cpu_count())

def write_json(path, data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+'.tmp'); temp.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n',encoding='utf-8'); temp.replace(path)

def stratified():
    out=set()
    for r in range(0,MOD,2):
        first=START+(r-START)%MOD; count=(STOP-first)//MOD+1
        h=hashlib.sha256(f'{SEED}:{r}'.encode('ascii')).digest()
        out.add(first+MOD*(int.from_bytes(h,'big')%count))
    require(len(out)==MOD//2,'Incomplete residue coverage'); return out

def replay_chunk(chunk):
    for y, expected in chunk:
        got=batch_row(expected[0],y)
        require(got==expected,f'Numerical mismatch y={y}, N={expected[0]}: {got} != {expected}')
    return len(chunk)

def audit(y, expected_report, selection):
    path=ROOT/'data'/f'batch_100k_1M_y{y}_batch.csv'; sha=digest(path)
    require(sha==expected_report['sha256'],f'Archive digest mismatch: {path.name}')
    stats={k:[0,0,None,None] for k in DEGREES}; extrema={}; selected={}; maxd=0; count=0
    with path.open(newline='') as f:
        reader=csv.reader(f); require(next(reader)==BATCH_FIELDS,'Unexpected batch schema')
        for raw in reader:
            vals=list(map(int,raw)); require(len(vals)==15,'Bad field count')
            N,z,split,lo,hi,H,small,rest,A,N0,depth,*L=vals; ps=primes(z)
            require(N==START+2*count and split==y and z==math.isqrt(N) and lo==z+1 and hi==N-z-1 and H==hi-lo+1 and small==sum(p<=y for p in ps) and rest==len(ps)-small,f'Bad parameters y={y}, N={N}')
            require(L==sorted(L) and L[-1]<=N0<=A<=H and 0<=N0 and 0<=depth<=rest,f'Bad structural invariant y={y}, N={N}')
            for k,v in zip(DEGREES,L):
                s=stats[k]; s[0]+=v>0; s[1]+=v<=0
                if s[2] is None or v<s[2]: s[2]=v; extrema[(k,'min')]=vals
                if s[3] is None or v>s[3]: s[3]=v; extrema[(k,'max')]=vals
            if N in selection or N in TARGETS: selected[N]=vals
            maxd=max(maxd,depth); count+=1
    require(count==450001 and maxd==expected_report['max_depth'] and {str(k):v for k,v in stats.items()}==expected_report['stats_certified_failed_min_max'],f'Aggregate mismatch y={y}')
    for vals in extrema.values(): selected[vals[0]]=vals
    require(selection<=selected.keys() and TARGETS<=selected.keys(),'Missing selected input')
    rows=[(y,v) for _,v in sorted(selected.items())]
    result=dict(rows=count,sha256=sha,max_depth=maxd,stats=stats,extremal_N={f'K{k}_{which}':v[0] for (k,which),v in extrema.items()},selected_rows=len(rows),stratified_rows=len(selection),targeted_inputs=sorted(TARGETS))
    return result,rows

def finite_checks():
    lower=lambda h,k:sum((-1)**j*v for j,v in enumerate(moments(h,k)))
    h=histogram(1000000,31); L=[lower(h,k) for k in DEGREES]; lp=sum(Fraction(-n*(t-1)*(t-3)*(t-4),12) for t,n in enumerate(h))
    require(h==[10764,16132,8754,4504,844,256,18] and L==[-10644,8716,10746,10764] and lp==Fraction(27268,3),'Single example mismatch')
    with (ROOT/'data/demo_minorant_N1M_y31_histogram.csv').open(newline='') as f: archived=list(csv.reader(f))
    require([int(r[1]) for r in archived[1:]]==h,'Archived demo histogram mismatch')
    cases=0
    for N in range(40,402,10):
        for y in (2,3,5):
            require(crt_moments(N,y,3)==moments(histogram(N,y),3),f'CRT mismatch N={N},y={y}'); cases+=1
    minL=min(lower(histogram(N,31),1) for N in range(1000,10001,2)); require(minL==28,'Sanity minimum mismatch')
    return dict(single=dict(histogram=h,lower_sums=L,LP=str(lp)),small_crt_cases=cases,sanity_cases=4501,sanity_minimum_K1=minL)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--out',type=Path,required=True); p.add_argument('--workers',type=int,default=min(4,os.cpu_count() or 1)); a=p.parse_args()
    if a.workers<1: p.error('workers must be positive')
    t=time.perf_counter(); a.out.mkdir(parents=True,exist_ok=True)
    archived=json.loads((ROOT/'provenance/verification.json').read_text())['archive']; selection=stratified(); results={}; work=[]
    for y in (13,31):
        result,rows=audit(y,archived[str(y)],selection); results[str(y)]=result; work.extend(rows)
        print(f'y={y}: {result["rows"]} structural checks; {len(rows)} selected for replay',flush=True)
    with (a.out/'sample_inputs.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['y','N','stratified','targeted','extremal']);w.writerows((y,v[0],int(v[0] in selection),int(v[0] in TARGETS),int(v[0] in results[str(y)]['extremal_N'].values())) for y,v in work)
    checked=0; chunks=[work[i:i+100] for i in range(0,len(work),100)]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for n in pool.map(replay_chunk,chunks):
            checked+=n
            if checked%5000==0: print(f'Replayed {checked}/{len(work)}',flush=True)
    require(checked==len(work),'Incomplete replay')
    report=dict(status='PASS',archive=results,modulus=MOD,seed=SEED,numerically_recomputed_rows=checked,mismatches=0,finite=finite_checks(),environment=environment(),workers=a.workers,elapsed_seconds=time.perf_counter()-t,source_sha256={p.name:digest(p) for p in sorted((ROOT/'code').glob('*.py'))})
    write_json(a.out/'verification.json',report); print(f'PASS: {checked} numerical row replays',flush=True)
if __name__=='__main__': main()
