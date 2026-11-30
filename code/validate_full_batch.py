#!/usr/bin/env python3
"""Regenerate historical batch rows in resumable shards and compare every integer."""
import argparse, csv, hashlib, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from itertools import zip_longest
from pathlib import Path
from minorant_lab import BATCH_FIELDS, batch_row
from verify import ROOT, START, STOP, require, digest, environment, write_json

# A successful shard is reusable only with identical input/code identity and hash.
def regenerate(task):
    y, first, last, folder, identity = task
    folder=Path(folder); stem=f'y{y}_{first}_{last}'; path=folder/(stem+'.csv'); meta=folder/(stem+'.json')
    t=time.perf_counter(); count=(last-first)//2+1
    if path.exists() and meta.exists():
        try:
            record=json.loads(meta.read_text())
            if record.get('identity')==identity and record.get('sha256')==digest(path) and record.get('rows')==count:
                return record
        except (ValueError,OSError): pass
    temp=path.with_suffix('.tmp')
    with temp.open('w',newline='',encoding='ascii') as f:
        w=csv.writer(f)
        for N in range(first,last+1,2): w.writerow(batch_row(N,y))
    temp.replace(path)
    record=dict(y=y,first=first,last=last,rows=count,sha256=digest(path),identity=identity,elapsed_seconds=time.perf_counter()-t,environment=environment())
    write_json(meta,record); return record

def compare(archived, regenerated, first,last):
    count=0
    with archived.open(newline='') as a, regenerated.open(newline='') as b:
        ra,rb=csv.reader(a),csv.reader(b)
        require(next(ra)==next(rb)==BATCH_FIELDS,'Batch header mismatch')
        aa=(r for r in ra if first<=int(r[0])<=last)
        for left,right in zip_longest(aa,rb):
            require(left is not None and right is not None,'Row count mismatch')
            require(list(map(int,left))==list(map(int,right)),f'Batch numerical mismatch at N={left[0]}: {left} vs {right}')
            count+=1
    require(count==(last-first)//2+1,'Incomplete batch comparison'); return count

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--workers',type=int,default=min(4,os.cpu_count() or 1));p.add_argument('--chunk-rows',type=int,default=2000);p.add_argument('--start',type=int,default=START);p.add_argument('--stop',type=int,default=STOP);a=p.parse_args()
    if not (START<=a.start<=a.stop<=STOP and a.start%2==a.stop%2==0 and a.workers>0 and a.chunk_rows>0): p.error('Invalid range, workers or chunk size')
    t=time.perf_counter(); a.out.mkdir(parents=True,exist_ok=True); folder=a.out/'shards';folder.mkdir(exist_ok=True)
    reportpath=a.out/'full_batch_validation.json';reportpath.unlink(missing_ok=True)
    archive_report=json.loads((ROOT/'provenance/verification.json').read_text())['archive']; sources={x.name:digest(x) for x in sorted((ROOT/'code').glob('*.py'))}; tasks=[]; batches={}
    for y in (13,31):
        arc=ROOT/'data'/f'batch_100k_1M_y{y}_batch.csv'; sha=digest(arc); require(sha==archive_report[str(y)]['sha256'],'Historical archive hash mismatch')
        identity=hashlib.sha256(json.dumps(dict(archive=sha,sources=sources),sort_keys=True).encode()).hexdigest()
        for first in range(a.start,a.stop+1,2*a.chunk_rows): tasks.append((y,first,min(a.stop,first+2*(a.chunk_rows-1)),str(folder),identity))
    # Concurrent workers produce independent shards; main process compares and assembles.
    checked=0; records=[]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        futures=[pool.submit(regenerate,task) for task in tasks]
        for future in as_completed(futures):
            rec=future.result(); records.append(rec); checked+=rec['rows']; print(f'Shard y={rec["y"]} N={rec["first"]}..{rec["last"]}; {checked}/{2*((a.stop-a.start)//2+1)} generated or hash-verified',flush=True)
    for y in (13,31):
        arc=ROOT/'data'/f'batch_100k_1M_y{y}_batch.csv'; out=a.out/f'batch_y{y}_regenerated.csv'; temp=out.with_suffix('.tmp')
        with temp.open('wb') as f:
            f.write((','.join(BATCH_FIELDS)+'\r\n').encode('ascii'))
            for rec in sorted((r for r in records if r['y']==y),key=lambda r:r['first']):
                path=folder/f'y{y}_{rec["first"]}_{rec["last"]}.csv'; require(digest(path)==rec['sha256'],'Shard changed during run');f.write(path.read_bytes())
        temp.replace(out); count=compare(arc,out,a.start,a.stop); orig_sha=digest(arc); new_sha=digest(out)
        batches[str(y)]=dict(rows_compared=count,mismatches=0,original_sha256=orig_sha,regenerated_sha256=new_sha,byte_identical_to_full_archive=orig_sha==new_sha)
    full=a.start==START and a.stop==STOP
    report=dict(status='PASS' if full else 'SMOKE_PASS',full_range=full,first=a.start,last=a.stop,rows_compared=sum(b['rows_compared'] for b in batches.values()),mismatches=0,batches=batches,workers=a.workers,chunk_rows=a.chunk_rows,elapsed_seconds_this_run=time.perf_counter()-t,environment=environment(),source_sha256=sources,command=sys.argv,shard_records=sorted(records,key=lambda r:(r['y'],r['first'])))
    write_json(reportpath,report);print(f'{report["status"]}: {report["rows_compared"]} rows numerically identical',flush=True)
if __name__=='__main__': main()
