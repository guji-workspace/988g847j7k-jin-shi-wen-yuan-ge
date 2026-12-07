"""给全书各册写册 yaml（中心库数据目录）：先行册保留原有键、合并 page_kinds 加 cover；其余册照先行册模板新建。都加 corpus: 1。
用法: gen_yamls.py <key> <书id> <书名> <plan.json> <data_dir> <kinds.json>"""
import json, sys, re, yaml
key, bid, name, plan, data, kinds = sys.argv[1:7]
P = json.load(open(plan)); w = 3 if len(P) >= 100 else 2
K = json.load(open(kinds))
ref = f"{key}_wyg_daizhige.txt"
for p in P:
    v = f"{p['no']:0{w}d}"; f = f"{data}/books/{v}.yaml"
    try:
        y = yaml.safe_load(open(f)); old = True
    except FileNotFoundError:
        y = {}; old = False
    pk = dict(y.get('page_kinds') or {})
    for kk, vv in K[v].items():
        if kk not in pk: pk[kk] = vv
    lines = [f'id: "{v}"', f"title: {name} 第{p['no']}册", f"raw_dir: data_full/{v}", 'raw_pattern: "{page}.png"',
             'cv_version: "0.10.31"', "corpus: 1          # 总号 1 = 底库 b37 + 书库 v1（WYG-B 12-07）", "dev_set: []",
             f"notes: \"{'先行册（开书体检用）' if old else '铺开册（WYG-B 12-07 登记）'}；Commons {p['vol']} djvu {p['start']}–{p['end']}；册划分见书仓 tools/vols_plan.json\"",
             "references:", f"  - {{file: {ref}, quality: best, line_is_column: true}}",
             "params:", "  align_ref:", "    page_pins: page_pins.jsonl"]
    extra = {k: y[k] for k in y if k not in ('id', 'title', 'raw_dir', 'raw_pattern', 'cv_version', 'corpus', 'dev_set', 'notes', 'references', 'params', 'page_kinds')}
    if extra: lines.append(yaml.safe_dump(extra, allow_unicode=True, sort_keys=False).rstrip())
    if (y.get('params') or {}).keys() - {'align_ref'}: raise SystemExit(f"{v} params 有别的键，手改")
    if pk:
        lines.append("page_kinds:"); lines += [f"  {k}: {json.dumps(vv)}" for k, vv in pk.items()]
    open(f, 'w').write("\n".join(lines) + "\n")
    print(v, 'old' if old else 'new', {k: len(vv) for k, vv in pk.items()})
