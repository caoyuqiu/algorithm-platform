#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import hashlib, json
from collections import defaultdict
from pathlib import Path

p = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目\data\backups\tc_sample.jsonl")
by = defaultdict(list)
for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
    line = line.strip()
    if not line:
        continue
    o = json.loads(line)
    by[o["pid"]].append((o["inp"], o["out"]))

def sig(cases):
    return hashlib.sha1(json.dumps(sorted(cases), ensure_ascii=False).encode("utf-8")).hexdigest()[:12]

for triplet in [(5021,5022,5023),(5045,5046,5047),(5174,5175,5176)]:
    sigs = {pid: sig(by[pid]) for pid in triplet}
    print(f"triplet {triplet}: counts={ {pid:len(by[pid]) for pid in triplet} } sigs={sigs}")
    print(f"   identical_testcases = {len(set(sigs.values())) == 1}")
    # show first inp/out of first two
    for pid in triplet[:2]:
        inp, out = by[pid][0]
        print(f"   #{pid} first inp={inp!r} out={out!r}")
    print()
