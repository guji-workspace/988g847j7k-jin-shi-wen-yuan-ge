"""按 pageprofile（表页 empty_runs、目录 mulu_runs）与拆页报告（无版框单页＝书衣）给每册出 page_kinds。
用法: gen_kinds.py <key> <plan.json> → stdout JSON {册: {table:[], roster:[], cover:[]}}"""
import json, sys
key, plan = sys.argv[1:3]
D = '/home/user/ai-team/全书整理/二十四史/文渊阁元数据/data'
S = '/home/user/work/split'
prof = json.load(open(f'{D}/pageprofile_{key}.json'))['vols']
P = json.load(open(plan)); w = 3 if len(P) >= 100 else 2
def rng(ps):
    ps = sorted(ps); out = []; s = p = None
    for x in ps:
        if s is None: s = p = x
        elif x == p + 1: p = x
        else: out.append((s, p)); s = p = x
    if s is not None: out.append((s, p))
    return [f"{a}-{b}" if a != b else str(a) for a, b in out]
leaves = lambda runs: {d for s, e in runs for d in range(s, e + 1)}
res = {}
for p in P:
    v = f"{p['no']:0{w}d}"; x = prof[p['vol']]
    rep = json.load(open(f"{S}/rep_{p['vol']}.json"))
    frameless = {r['page'] for r in rep if r['kind'] == 'top-frameless-one-page'}
    rows = [r for r in json.load(open(f"{S}/splits_{p['vol']}.json")) if p['start'] <= r['ia_leaf'] <= p['end']]
    emp, mulu = leaves(x['empty_runs']), leaves(x['mulu_runs'])
    t, ro, co = [], [], []
    for k, r in enumerate(rows, 1):
        L = r['ia_leaf']
        if L in frameless and r['canvas_seq'].endswith('a'): co.append(k)
        elif L in emp: t.append(k)
        elif L in mulu: ro.append(k)
    res[v] = {k: rng(vv) for k, vv in (('table', t), ('roster', ro), ('cover', co)) if vv}
print(json.dumps(res, ensure_ascii=False))
