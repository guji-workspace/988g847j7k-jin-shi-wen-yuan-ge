# 开书包（备份）

2026-12-07 WYG-B（账号 B G6 组）：
- `splits_<Commons册>.json`、`rep_<Commons册>.json`：detect＋mk_splits 拆页表与报告（Commons djvu 来自 open-guji-cv Actions run 47299661188 的 artifact，sha1 核过）。先行册与 R2 已登记页表逐页一致；全书各册据此登记 r001。
- `src_sizes/<Commons册>.json`：djvused 量的每页宽高（键 `s1:<册>_<页>.tif`），`guji source pagemeta --src-sizes` 用。
- `page_kinds.json`：`tools/gen_kinds.py` 出的各册页型（table／roster 按 ai-team 文渊阁元数据 pageprofile，cover＝拆页无版框单页的书衣页），已写进中心库册 yaml。
- `1f/`：先行册沙箱借库首跑统计（`tools/stats_1f.py` 输出）与 `guji seg check` 报告。
