#!/usr/bin/env python3
"""Compile, execute and verify the independent coordinate-factor replay."""
import argparse, csv, hashlib, json, os, platform, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
from verify import require,digest,environment,write_json
from validate_full_batch import compare

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--compiler',default='g++');p.add_argument('--msvc',action='store_true');p.add_argument('--native',action='store_true');p.add_argument('--workers',type=int,default=min(4,os.cpu_count() or 1));p.add_argument('--start',type=int,default=100000);p.add_argument('--stop',type=int,default=1000000);a=p.parse_args()
    if not (100000<=a.start<=a.stop<=1000000 and a.start%2==a.stop%2==0 and a.workers>0):p.error('Invalid range or worker count')
    if a.msvc and a.native:p.error('--native is available with GCC/Clang, not MSVC')
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);report=out/'factor_pair_validation.json';report.unlink(missing_ok=True);source=ROOT/'code/factor_pair_verify.cpp';binary=out/('factor_pair_verify.exe' if os.name=='nt' else 'factor_pair_verify');t=time.perf_counter()
    compiler=a.compiler if not a.msvc or a.compiler!='g++' else 'cl'
    if a.msvc:
        command=[compiler,'/nologo','/std:c++17','/O2','/EHsc',str(source),f'/Fe:{binary}'];version=subprocess.run([compiler],capture_output=True,text=True,errors='replace')
    else:
        command=[compiler,'-std=c++17','-O3','-pthread',*(['-march=native'] if a.native else []),str(source),'-o',str(binary)];version=subprocess.run([compiler,'--version'],capture_output=True,text=True,errors='replace',check=True)
    subprocess.run(command,cwd=out,check=True)
    execution=[str(binary),str(a.start),str(a.stop),str(a.workers),str(out)];result=subprocess.run(execution,check=True,capture_output=True,text=True);print(result.stdout,flush=True)
    archive=json.loads((ROOT/'provenance/verification.json').read_text())['archive'];batches={}
    for y in (13,31):
        old=ROOT/'data'/f'batch_100k_1M_y{y}_batch.csv';new=out/f'batch_y{y}_factor_pair.csv';oldsha=digest(old);require(oldsha==archive[str(y)]['sha256'],'Historical input hash mismatch');n=compare(old,new,a.start,a.stop);newsha=digest(new);batches[str(y)]=dict(rows_compared=n,mismatches=0,original_sha256=oldsha,regenerated_sha256=newsha,byte_identical_to_full_archive=oldsha==newsha)
    full=(a.start,a.stop)==(100000,1000000);r=dict(status='PASS' if full else 'SMOKE_PASS',method='separate-coordinate factor counts, wheel enumeration, shared-prime correction',full_range=full,first=a.start,last=a.stop,rows_compared=sum(x['rows_compared'] for x in batches.values()),mismatches=0,batches=batches,workers=a.workers,compiler_version=(version.stdout+version.stderr).strip(),compile_command=command,execution_command=execution,source_sha256=digest(source),binary_sha256=digest(binary),comparison_source_sha256={x:digest(ROOT/'code'/x) for x in ('verify.py','validate_full_batch.py')},environment=environment(),elapsed_seconds=time.perf_counter()-t,program_output=result.stdout.strip())
    write_json(report,r);print(f'{r["status"]}: {r["rows_compared"]} rows compared; 0 mismatches',flush=True)
if __name__=='__main__':main()
