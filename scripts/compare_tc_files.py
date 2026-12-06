#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""比较"基础/进阶/挑战"三件套的磁盘测试用例是否完全相同。"""
import hashlib
from pathlib import Path

ROOT = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目")
TC = ROOT / "data" / "testcases"

def load_cases(pid):
    d = TC / str(pid)
    if not d.is_dir():
        return []
    ins = sorted(p for p in d.glob("*.in"))
    outs = {p.stem: p for p in d.glob("*.out")}
    cases = []
    for ip in ins:
        op = outs.get(ip.stem)
        if not op:
            continue
        cases.append((ip.read_text(encoding="utf-8", errors="replace"),
                      op.read_text(encoding="utf-8", errors="replace")))
    return cases

def sig(cases):
    return hashlib.sha1(repr(sorted(cases)).encode("utf-8")).hexdigest()[:12]

triplets = [(5021,5022,5023),(5045,5046,5047),(5174,5175,5176),
            (5051,5052,5053),(5177,5178,5179),(5192,5193,5194)]
for trip in triplets:
    info = {}
    for pid in trip:
        c = load_cases(pid)
        info[pid] = (len(c), sig(c))
    identical = len(set(s for _, s in info.values())) == 1
    print(f"{trip}  counts/sigs={info}  identical={identical}")
    if identical:
        # show first case of first pid
        c = load_cases(trip[0])
        if c:
            print(f"   sample in={c[0][0]!r} out={c[0][1]!r}")
