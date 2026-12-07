#!/bin/bash
# 用法 run_vol.sh <书> <册...>  （沙箱整册首跑，cv 0.10.31）
# 1f 借库首跑沙箱跑法（2026-12-07 账号 B G6）。/home/user/work 下：ws_<书>/ 是书仓副本＋db pull（读令牌）＋source pull；env.sh 设
# GUJI_DATA_TOKEN=读令牌、GUJI_PRODUCTS_DIR／GUJI_GLYPH_DB（拷 ws_<书>/output/glyph.db）／GUJI_FEEDBACK_DIR（内建空 events/）指 sandbox/，
# GUJI_AUTO_BACKFILL=0 GUJI_AUTO_ONLINE_LISTS=0，G＝装 cv 0.10.31 的 venv 里的 guji。统计用 tools/stats_1f.py。
B=$1; shift; . /home/user/work/env.sh
cd /home/user/work/ws_$B
for v in "$@"; do
  s=$(date +%s)
  timeout 14400 $G pipeline guji_default $v -w . --pages all --no-pack > /home/user/work/log_${B}_${v}.log 2>&1
  echo "$B $v rc=$? $(( $(date +%s)-s ))s" >> /home/user/work/runs.txt
done
