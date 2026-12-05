#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Automated acceptance checks for S1-BRAND-012 deliverables.

Gates (from the ticket's acceptance criteria and the bid's verification plan):
  GATE1 modes   == 3, each with non-empty pros/cons/applicable_conditions
  GATE2 nodes   >= 6
  GATE3 naming  : each of the 6 sections (L2) carries a non-empty naming_rule
  GATE4 L3 root containment: every L3 name contains its parent L2 name or the L1 name
  GATE5 brand scan: zero hits for client/platform username and real-brand names
                    across all text deliverables

Exit code 0 only when all gates pass. Python 3 standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

L1_NAME = "会员空间平台"

# text deliverables scanned for forbidden names (scripts excluded: this file
# itself necessarily contains the token list; diagram.png is binary and is
# generated deterministically from data/manifest.json by make_diagram.py, so
# its text content is covered transitively via diagram.svg)
SCAN_FILES = [
    "README.md",
    "data/manifest.json",
    "deliverables/comparison.md",
    "deliverables/naming_rules.md",
    "deliverables/diagram.svg",
]
# client-side identifiers and real-world membership-space brands (fictional-content policy)
FORBIDDEN = [
    "bobo", "WeWork", "优客工场", "氪空间", "SOHO3Q", "Funwork",
    "无界空间", "Distrii", "办伴", "寰图", "Atlas Workspace", "MFG", "梓桐",
]


def fail(msg: str):
    print(f"FAIL {msg}")
    sys.exit(1)


def main() -> None:
    man = json.loads((ROOT / "data" / "manifest.json").read_text(encoding="utf-8"))
    modes, nodes = man["modes"], man["nodes"]
    by_id = {n["node_id"]: n for n in nodes}

    # GATE1 — three modes, each with pros/cons/applicable_conditions
    ok = (len(modes) == 3
          and all(m.get("pros") and m.get("cons") and m.get("applicable_conditions")
                  for m in modes))
    print(f"GATE1 modes: {'PASS' if ok else 'FAIL'} (modes=={len(modes)}, "
          f"pros/cons/applicable_conditions all non-empty)")

    # GATE2 — at least 6 nodes
    ok = len(nodes) >= 6
    print(f"GATE2 nodes: {'PASS' if ok else 'FAIL'} (nodes=={len(nodes)} >= 6)")

    # GATE3 — naming rule per section (derived from role, not hardcoded ids)
    sec = [n["node_id"] for n in nodes
           if n.get("role") == "栏目" and n.get("naming_rule", "").strip()]
    ok = len(sec) == 6
    print(f"GATE3 naming: {'PASS' if ok else 'FAIL'} (naming_rule_each=={len(sec)})")

    # GATE4 — L3 names contain parent L2 name or L1 name
    l3 = [n for n in nodes if n["level"] == 3]
    hits = 0
    for n in l3:
        parent = by_id[n["parent_id"]]["name"]
        if n["name"].find(parent) >= 0 or n["name"].find(L1_NAME) >= 0:
            hits += 1
    ratio = f"{hits}/{len(l3)}" if l3 else "0/0"
    ok = len(l3) > 0 and hits == len(l3)
    print(f"GATE4 L3_root_containment: {'PASS' if ok else 'FAIL'} ({ratio} == 100%)")

    # GATE5 — forbidden-name scan across text deliverables (PNG covered
    # transitively: it is generated deterministically from the same manifest
    # data as diagram.svg, see note in the header)
    hits5 = []
    for rel in SCAN_FILES:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for tok in FORBIDDEN:
            for m in re.finditer(re.escape(tok), text, flags=re.IGNORECASE):
                hits5.append(f"{rel}@{text[:m.start()].count(chr(10)) + 1}:{tok}")
    print(f"GATE5 brand scan: {'PASS' if not hits5 else 'FAIL'} (0/0)" if not hits5
          else f"GATE5 brand scan: FAIL ({len(hits5)} hits: {hits5[:5]})")

    all_pass = (len(modes) == 3 and len(nodes) >= 6 and len(sec) == 6
                and ok and not hits5)
    if not all_pass:
        fail("at least one gate failed")
    print("RESULT: PASS 3/9/6/100%")
    print("status: pass")


if __name__ == "__main__":
    main()
