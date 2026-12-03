#!/usr/bin/env python3
"""Validate and export ACTUAL original-recording IDs for a historical split.

The input must come from the original training run or its recorded split metadata.
This script DOES NOT infer or invent a split from a claimed 70/15/15 ratio.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

EXPECTED_SPLITS = ("train", "validation", "test")
FIELDS = ("recording_id", "label", "split")


def validate_and_export(source: Path, target: Path, *, expect_uconn: bool = False):
    with source.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError(f"Input must contain columns {FIELDS}")
        rows = [{k:(r[k] or "").strip() for k in FIELDS} for r in reader]
    if not rows:
        raise ValueError("No original recordings provided")
    seen = set()
    for r in rows:
        if not r["recording_id"] or not r["label"] or r["split"] not in EXPECTED_SPLITS:
            raise ValueError(f"Invalid row: {r}")
        if r["recording_id"] in seen:
            raise ValueError(f"Duplicate recording_id: {r['recording_id']}")
        seen.add(r["recording_id"])
    counts = Counter(r["split"] for r in rows)
    if any(counts[k] == 0 for k in EXPECTED_SPLITS):
        raise ValueError(f"Missing split: {dict(counts)}")
    if expect_uconn:
        classes = Counter(r["label"] for r in rows)
        if len(rows) != 936 or len(classes) != 9 or any(v != 104 for v in classes.values()):
            raise ValueError(f"UCONN manuscript describes 936 recordings / 9 classes x 104; found {len(rows)} and {classes}")
        # Historical split ratio is approximate: display counts, do not impose an invented exact split.
        if any(abs(counts[k] / len(rows) - p) > 0.04 for k,p in (("train",.70),("validation",.15),("test",.15))):
            raise ValueError(f"Split counts conflict with manuscript approximate ratios: {dict(counts)}")
    target.mkdir(parents=True, exist_ok=True)
    for split in EXPECTED_SPLITS:
        dest = target / f"uconn_{split}_recordings.csv"
        selected = sorted((r for r in rows if r["split"] == split),key=lambda r:r["recording_id"])
        with dest.open("w",encoding="utf-8",newline="") as file:
            w=csv.DictWriter(file, fieldnames=FIELDS);w.writeheader();w.writerows(selected)
    dest = target / "uconn_split_master.csv"
    with dest.open("w",encoding="utf-8",newline="") as file:
        w=csv.DictWriter(file, fieldnames=FIELDS);w.writeheader();w.writerows(sorted(rows,key=lambda r:r["recording_id"]))
    fingerprint=hashlib.sha256(dest.read_bytes()).hexdigest()
    (target/"uconn_split_master.sha256").write_text(f"{fingerprint}  uconn_split_master.csv\n",encoding="utf-8")
    print(f"Validated {len(rows)} original recordings, split counts {dict(counts)}")
    print(f"CSV fingerprint: {fingerprint}")
    return counts


def main():
    p=argparse.ArgumentParser(description="Export verified historical original-recording lists")
    p.add_argument("--original-index",required=True,type=Path,help="recording_id,label,split CSV from ORIGINAL run")
    p.add_argument("--output-dir",default=Path("splits"),type=Path)
    p.add_argument("--expect-uconn",action="store_true")
    x=p.parse_args();validate_and_export(x.original_index,x.output_dir,expect_uconn=x.expect_uconn)

if __name__ == "__main__":main()