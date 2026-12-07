import json,sys,collections
from guji_manager.datastore import sources as S
from guji_manager import cli_source as C
book, plan, splits_dir, pins = sys.argv[1:5]
P = json.load(open(plan)); width = 3 if len(P) >= 100 else 2
src = C._src()
pinc = collections.Counter(json.loads(l)['book'] for l in open(pins))
reg = [v.split('/')[-1] for v in sys.argv[5].split(',')]
for p in P:
    v = f"{p['no']:0{width}d}"
    rows = [r for r in json.load(open(f"{splits_dir}/splits_{p['vol']}.json")) if p['start'] <= r['ia_leaf'] <= p['end']]
    line = f"{v} new {len(rows)} pins {pinc.get(v,0)}"
    if v in reg:
        t = S.read_table(src, book, v); pg = t['pages']
        a = [(x['seq'], tuple(x['ops'][0]['crop'])) for x in pg]
        b = [(r['canvas_seq'], tuple(r['xywh'])) for r in rows]
        same = sum(1 for x, y in zip(a, b) if x == y)
        line += f" | R2 {len(pg)} 逐页相同 {same}"
    print(line)
