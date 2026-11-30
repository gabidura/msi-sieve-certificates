#!/usr/bin/env python3
"""Regenerate diagnostic CSVs and v15 CRT/calibration, validating archived data."""
import argparse, csv, json, subprocess, sys, time, math
from pathlib import Path
from fractions import Fraction as F
from minorant_lab import histogram
from extended_diagnostics import segmented_histogram
from verify import ROOT, require, digest, environment, write_json
from verify_v15 import check, calibration

def compare_csv(old,new):
    with old.open(newline='') as a,new.open(newline='') as b:
        ra,rb=csv.DictReader(a),csv.DictReader(b);require(ra.fieldnames==rb.fieldnames,'CSV schema mismatch');aa,bb=list(ra),list(rb)
    require(aa==bb,f'CSV field mismatch: {old.name}');return len(aa)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True); t=time.perf_counter()
    run=lambda file,*args:subprocess.run([sys.executable,'-O',str(ROOT/'code'/file),*map(str,args)],check=True)
    # Six explicit comparisons, not a reconstruction of the undocumented v14 six tests.
    cases=[(100002,13,4096),(100002,31,8192),(200004,13,8192),(200004,31,16384),(1000000,31,65536),(1000000,31,2000000)]
    for N,y,block in cases:require(segmented_histogram(N,y,block)==histogram(N,y),f'Segmented mismatch {N},{y},{block}')
    sample=a.out/'signed_diagnostics.csv';extended=a.out/'extended_diagnostics.csv'
    run('minorant_lab.py','sample','--start',100002,'--stop',1000000,'--step',29998,'--out',sample)
    ns=compare_csv(ROOT/'data/signed_diagnostics.csv',sample)
    with sample.open(newline='') as f: rows=list(csv.DictReader(f))
    ref=[r for r in rows if r['K']==r['K_reference']]; equal=sum(int(r['K'])>=int(r['max_depth']) for r in ref)
    require(ns==556 and len(ref)==124 and equal==96 and all(r['certified']=='1' for r in ref),'Reference sample summary mismatch')
    for r in rows:
        K=int(r['K']); M=list(map(int,r['actual_binomial_moments'].split(';'))); e=list(map(F,r['reference_binomial_moments_exact'].split(';')));L=sum((-1)**j*M[j] for j in range(K+1));S=sum((-1)**j*e[j] for j in range(K+1)); D=F(L,M[0])-S;pi=float(r['pi0']);rho=float(r['rho']);threshold=float(r['finite_threshold']);gap=float(r['reference_relative_gap'])
        require(L==int(r['lower_sum']) and float(S)==float(r['S_K']) and float(D)==float(r['D_K']) and (L>0)==(r['certified']=='1')==(rho>threshold) and math.isclose(rho,float(D)/pi,rel_tol=1e-12,abs_tol=1e-14) and math.isclose(gap,1+threshold,rel_tol=1e-12,abs_tol=1e-14),'Diagnostic identity mismatch')
    run('extended_diagnostics.py','--out',extended);ne=compare_csv(ROOT/'data/extended_diagnostics.csv',extended);require(ne==7,'Wrong extended row count')
    with extended.open(newline='') as f: ext={int(r['N']):r for r in csv.DictReader(f)}
    # Recompute larger CRT evidence with active checks, preserve original rounded calibration.
    crt=[check(N,13) for N in (100002,200004)];require(crt==json.loads((ROOT/'data/crt_checks.json').read_text()),'Large CRT report mismatch');(a.out/'crt_checks.json').write_text(json.dumps(crt,indent=2)+'\n')
    cal=calibration();calpath=a.out/'calibration.csv'
    for r in cal:require(f'{float(ext[r["N"]]["count_ratio"]):.4f}'==f'{r["observed_v14"]:.4f}','Rounded Table 6 observation mismatch')
    with calpath.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=cal[0]);w.writeheader();w.writerows(cal)
    compare_csv(ROOT/'data/calibration.csv',calpath)
    report=dict(status='PASS',segmented_vs_histogram_cases=[dict(N=N,y=y,block=b) for N,y,b in cases],signed_rows=ns,reference_selected_rows=len(ref),reference_selected_certificates_equal_count_due_to_degree=equal,extended_rows=ne,large_crt_cases=2,large_crt_divisors=sum(r['divisors_evaluated'] for r in crt),calibration_rows=len(cal),archive_byte_equality={name:digest(ROOT/'data'/name)==digest(a.out/name) for name in ['signed_diagnostics.csv','extended_diagnostics.csv','crt_checks.json','calibration.csv']},source_sha256={p.name:digest(p) for p in sorted((ROOT/'code').glob('*.py'))},environment=environment(),elapsed_seconds=time.perf_counter()-t,command=sys.argv)
    write_json(a.out/'extended_validation.json',report); print('PASS: diagnostic regeneration',flush=True)
if __name__=='__main__':main()
