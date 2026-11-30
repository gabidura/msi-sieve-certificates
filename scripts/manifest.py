#!/usr/bin/env python3
"""Create or verify an immutable release manifest (exclude local run outputs)."""
import argparse,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; MANIFEST=ROOT/'MANIFEST.sha256'
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def included(p):
    rel=p.relative_to(ROOT)
    return p.is_file() and p!=MANIFEST and rel.parts[0] not in ('runs', '.git') and '__pycache__' not in rel.parts and not p.name.endswith('.tmp')
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--create',action='store_true');args=a.parse_args()
    if args.create:
        MANIFEST.write_text(''.join(f'{digest(p)}  {p.relative_to(ROOT).as_posix()}\n' for p in sorted(ROOT.rglob('*')) if included(p)),encoding='utf-8');return
    expected={}
    for line in MANIFEST.read_text(encoding='utf-8').splitlines():
        h,name=line.split('  ',1);p=ROOT/name
        if p.resolve().is_relative_to(ROOT.resolve()) is False or not p.is_file() or digest(p)!=h:raise SystemExit(f'FAIL: {name}')
        expected[name]=h
    print(f'PASS: {len(expected)} packaged file hashes')
if __name__=='__main__':main()
