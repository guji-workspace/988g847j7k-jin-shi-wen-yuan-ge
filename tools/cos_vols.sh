#!/bin/bash
# cos_vols.sh <书id> <标签> <册 Commons册 ...对>：指定册补旁车＋COS 上传＋抽查
id=$1; tag=$2; shift 2
eval "$(cd /home/user/guji-dev-secret && python3 gsecrets.py export --names COS_BUCKET,COS_REGION,SH_COS_SECRET_ID,SH_COS_SECRET_KEY)"
export GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_PROD GUJI_ACTOR=WYG-B XDG_CACHE_HOME=/home/user/work/xdg_$id_$tag; G=/home/user/work/venv31/bin/guji
mkdir -p /home/user/work/cos_cache_${id}_$tag $XDG_CACHE_HOME; cd /tmp
while [ $# -gt 0 ]; do v=$1; n=$2; shift 2
  $G source pagemeta-check $id $v >/dev/null 2>&1 || $G source pagemeta $id $v --src-sizes /home/user/work/sizes/$n.json --why "文渊阁开书：登记后补页面范围旁车（WYG-B 12-07）" 2>&1 | tail -1
  $G source cos-tier $id $v --cache /home/user/work/cos_cache_${id}_$tag --upload 2>&1 | grep -E '✓|✗' | tr '\n' ' '
  echo; $G source cos-check $id $v --iou-min 0.85 2>&1 | grep -E '✓|✗' | tail -2
done > /home/user/work/cos_${id}_$tag.log 2>&1
echo "$id $tag cos done" >> /home/user/work/cos_done.txt
