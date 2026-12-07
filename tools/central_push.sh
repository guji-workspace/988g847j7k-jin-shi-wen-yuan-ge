#!/bin/bash
# central_push.sh <key> <书id> <书名> <仓名>   全书册 yaml＋cover 页型＋corpus 钉号＋auto_backfill 关，推中心库（用户 12-07 授权）
k=$1; id=$2; name=$3; r=/home/user/$4
export GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_PROD GUJI_DATA_HOME=/home/user/work/dh GUJI_ACTOR=WYG-B; G=/home/user/work/venv31/bin/guji
cd /home/user/work/ws_$k
$G db pull -w . --no-rebuild 2>&1 | grep -E '"changed_files"'
python3 /home/user/work/gen_yamls.py $k $id $name $r/tools/vols_plan.json /home/user/work/dh/main/$id /home/user/work/res/kinds_$k.json | tr '\n' ' '; echo
sed -i 's/auto_backfill: true/auto_backfill: false   # 用户 12-04 口径：首轮人审后按汉书口径再开（WYG-B 12-07 改）/' workspace.yaml
$G corpus init -w . --base 37 2>&1 | tail -1
for f in /home/user/work/dh/main/$id/books/*.yaml; do v=$(basename $f .yaml); $G corpus pin -w . --vol $v --from-n 1 --global-ver 37 --book-ver 1 --note "开书：底库 b37 + 书库 v1（WYG-B 12-07）" >/dev/null 2>&1; $G corpus verify -w . --vol $v 2>&1 | grep -q '"clean": true' || echo "verify 不干净 $v"; done
$G db push -w . --dry-run 2>&1 | python3 -c "
import json,sys; d=json.load(sys.stdin); t={k:v for k,v in d['per_table'].items() if v['insert'] or v['update'] or v['delete']}; print('dry-run', t, d['problems'])
dl=sum(v['delete'] for v in d['per_table'].values()); sys.exit(1 if dl else 0)" || { echo "有删除，停"; exit 1; }
[ "$5" = "go" ] && $G db push -w . 2>&1 | grep -E '"rev_to"' && $G db status -w . 2>&1 | grep -E 'behind|unpushed'
