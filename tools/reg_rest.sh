#!/bin/bash
# reg_one.sh <仓名前缀> <书名> <先行册号集合>
export GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_PROD GUJI_ACTOR=WYG-B
r=/home/user/$1-shi-wen-yuan-ge; id=${1%%-*}
only=$(python3 -c "import json;pil={$3};print(','.join(str(p['no']) for p in json.load(open('$r/tools/vols_plan.json')) if p['no'] not in pil))")
[ -z "$only" ] && { echo "$id only 空，停" >> /home/user/work/reg_done.txt; exit 1; }
mkdir -p /tmp/reg_$id && cd /tmp/reg_$id
/home/user/work/venv31/bin/python $r/tools/reg_vols_wyg.py $id /home/user/work/regsrc $r/tools/vols_plan.json --only $only --title $2 --by WYG-B > /home/user/work/reg_$id.log 2>&1
echo "$id rc=$?" >> /home/user/work/reg_done.txt
