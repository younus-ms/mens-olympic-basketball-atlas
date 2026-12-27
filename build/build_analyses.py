#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_analyses.py -- driver for the numbered analysis set.

  analyses_core.py      helpers, data loading, section 1 (Egypt) and 2 (Africa)
  analyses_editions.py  section 3 (one analysis per tournament) and 4 (teams and champions)
  analyses_records.py   section 5 (records)
  analyses_compare.py   section 6 (comparisons)
  analyses_more.py      the closing block of Africa detail and single-game records

Every module appends to the same list, so ids run 1..N in screen order.
Output: ../data/analyses.json
"""
import json
import os

import analyses_core as core
import analyses_editions          # noqa: F401  (appends to core.OUT)
import analyses_records           # noqa: F401
import analyses_compare           # noqa: F401
import analyses_more              # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(os.path.join(HERE, "..", "data"))

for i, a in enumerate(core.OUT, start=1):
    a["id"] = i

by_section = {}
for a in core.OUT:
    by_section[a["section"]] = by_section.get(a["section"], 0) + 1

with open(os.path.join(DATA, "analyses.json"), "w", encoding="utf-8") as fh:
    json.dump(core.OUT, fh, ensure_ascii=False, separators=(",", ":"))
print("analyses: %d  %s" % (len(core.OUT), by_section))
