#!/usr/bin/env python3
"""Fail loudly until actual historical split IDs and provenance are supplied."""
from pathlib import Path
import csv
import sys

ROOT=Path(__file__).resolve().parents[1]
required=[ROOT/'splits'/f'uconn_{s}_recordings.csv' for s in ('train','validation','test')]
missing=[str(x.relative_to(ROOT)) for x in required if not x.is_file()]
if missing:
    print('INCOMPLETE: verified historical recording lists have NOT been supplied.')
    for x in missing:print('  -',x)
    sys.exit(2)
ids=[]
for path in required:
    with path.open(newline='',encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    if not rows or any(not r.get('recording_id') or not r.get('label') for r in rows):
        sys.exit(f'INCOMPLETE: {path} contains invalid/empty records')
    ids.extend(r['recording_id'] for r in rows)
if len(set(ids))!=len(ids):sys.exit('INVALID: cross-split recording ID leakage')
if len(ids)!=936:sys.exit(f'INCOMPLETE: manuscript claims 936 recordings; got {len(ids)}')
print('PASS: manifest IDs unique, 936 recordings present. Check filenames against actual source files separately.')