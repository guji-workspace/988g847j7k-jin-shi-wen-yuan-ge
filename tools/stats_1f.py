#!/usr/bin/env python3
"""先行册借库首跑（沙箱）统计：放行率（整册／正文页）、待审构成、对位情况、页闸。

用法：python3 stats1f.py <产物目录> <册> <册 yaml> [--json out.json]
正文页＝不在册 yaml page_kinds（table／roster 等）里、且有格的页。
"""
import collections
import glob
import json
import os
import re
import sys

import yaml


def pg(f):
    return int(re.sub(r"\D", "", os.path.basename(f)))


def expand(ranges):
    s = set()
    for r in ranges or []:
        r = str(r)
        if "-" in r:
            a, b = r.split("-")
            s.update(range(int(a), int(b) + 1))
        else:
            s.add(int(r))
    return s


def main():
    prod, vol, vy = sys.argv[1:4]
    out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    d = f"{prod}/{vol}"
    cfg = yaml.safe_load(open(vy))
    kinds = {k: expand(v) for k, v in (cfg.get("page_kinds") or {}).items()}
    special = set().union(*kinds.values()) if kinds else set()

    tot = collections.Counter()
    body = collections.Counter()
    low = []
    for f in glob.glob(f"{d}/decide_gate/p*.json"):
        m = json.load(open(f))["decide_gate"]["metrics"]
        p = pg(f)
        tot["cells"] += m["n_cells"]; tot["admit"] += m["n_admit"]; tot["pages"] += 1
        if p not in special and m["n_cells"] > 0:
            body["cells"] += m["n_cells"]; body["admit"] += m["n_admit"]; body["pages"] += 1
            if m["n_cells"] >= 20 and m["n_admit"] / m["n_cells"] < 0.8:
                low.append((p, m["n_admit"], m["n_cells"]))

    doubts = collections.Counter()
    doubts_body = collections.Counter()
    for f in glob.glob(f"{d}/char_decide/p*.json"):
        p = pg(f)
        for col in json.load(open(f))["char_decide"]["columns"]:
            for ch in col["chars"]:
                if ch["admit"]:
                    continue
                k = (ch["doubts"] or ["(无原因)"])[0]
                k = re.sub(r"\(.*?\)|（.*?）|[0-9.=]+", "", k).strip()
                doubts[k] += 1
                if p not in special:
                    doubts_body[k] += 1

    anchor = collections.Counter()
    notanch = []
    for f in glob.glob(f"{d}/align_ref/p*.json"):
        a = json.load(open(f))["align_ref"]
        p = pg(f)
        anchor[(a.get("anchored"), a.get("anchor_via"))] += 1
        if not a.get("anchored") and p not in special:
            notanch.append((p, (a.get("note") or "")[:30]))

    bdg = collections.Counter()
    bdg_rej = []
    for f in glob.glob(f"{d}/border_detect_gate/p*.json"):
        m = json.load(open(f))
        m = m.get("border_detect_gate_manifest") or m.get("border_detect_gate") or {}
        ok = m.get("admitted")
        bdg[ok] += 1
        if not ok:
            bdg_rej.append(pg(f))

    r = lambda c: round(100 * c["admit"] / max(c["cells"], 1), 2)
    res = {
        "vol": vol,
        "pages": tot["pages"], "cells": tot["cells"], "admit": tot["admit"], "rate": r(tot),
        "body_pages": body["pages"], "body_cells": body["cells"], "body_admit": body["admit"], "body_rate": r(body),
        "pending": tot["cells"] - tot["admit"], "pending_body": body["cells"] - body["admit"],
        "pending_top": doubts.most_common(10), "pending_body_top": doubts_body.most_common(8),
        "anchor": {str(k): v for k, v in anchor.items()},
        "not_anchored_body": sorted(notanch),
        "low_body_pages": sorted(low),
        "page_gate": {str(k): v for k, v in bdg.items()}, "page_gate_reject": sorted(bdg_rej),
        "special_pages": {k: len(v) for k, v in kinds.items()},
    }
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if out:
        json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
