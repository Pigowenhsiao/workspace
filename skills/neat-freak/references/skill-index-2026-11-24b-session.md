# neat-freak session 2026-11-24 18:00 CST（/home/x）

## 結果：五 Phase 全綠（2 項修復）

## Phase 1 — Vault
- 工作樹乾淨；fetch 後落後 origin/main **15 commits**（遠端主機正常 ingest：mail-triage / HF papers / news / synthesis）→ `git merge --ff-only` 拉齊至 0/0。
- `git fsck --full` 無輸出（無 dangling）。
- 新檔落點稽核（HHHH-1119）：11-21 以來新增檔全落在 canonical 目錄 + `11-MOC`/`15-Docs`/`_scripts`，無 legacy 污染。

## Phase 2 — Memory（Pattern MMMM 守門實戰）
- P0 / P2 byte-identical。P1-90days.md 差異：**repo 副本才是正確形態**（跨主機「兩邊並陳」：pigo 段 + /home/x 實測註記），canonical（/home/x）是本機視角版。
- **糾正**：起初依 cron 指令「以 ~/.hermes/memory/ 為準」直接覆寫 repo 副本 → 會砍掉 `/home/pigo` 的 Email/xurl/mail-triage 段落，違反 Pattern MMMM 共用協定 → `git checkout` 還原，改為**目標性更新**：repo 副本的 /home/x 實測註記刷新為 11-24 覆核版（commit `d601bd42`）。
- 本機實測佐證：himalaya / xurl / gmail_app_password / himalaya config **皆不存在**；`cron/jobs.json` 6 job 無 mail-triage。
- **教訓**：cron 指令「以 X 為準同步」對**跨主機共用檔**不適用——先讀檔頭守門協定再決定方向。Pattern MMMM 的 repo 副本不是 canonical 的落後副本，是**兩邊並陳的超集**，不該被單向覆寫。

## Phase 3 — Skills
- `sync-check.py` CLEAN；三份 neat-freak SKILL.md md5 全等（`a75560ec…`）。
- **口徑修復**：Category Map sum 761 vs actual 760 → Knowledge & Obsidian 38→37（commit `aefea477`，push；competing-commit guard 通過）。修復後三口徑 760/760/760、雙向比對 disk 760 = listed 760、RRR 語意補測 0 mismatches。
- `skill-collision-check.py`：92 同名群 / 82 AMBIG（上輪 83，持平）；cron-declared skill（neat-freak）可解析，UNRESOLVABLE=[]。
- canonical↔workspace 真分歧 35 檔、superset 測試 **0 可機械同步**（Pattern TTT 常態）。
- ⚠️ **踩坑再現**：`/usr/bin/python3` 內跑 `subprocess diff -rq` 未帶 `LC_ALL=C` → 中文 locale 下輸出變「Files…不同」格式，`startswith('Files ')` 匹配 0 → 假綠燈「diffs: 0」，與同一 shell 的 `LC_ALL=C diff | grep -c` 得 35 矛盾。**任何解析 diff/git 輸出的 Python 必須 `env=dict(os.environ, LC_ALL='C')`**（11-24 session 已記錄 diff/grep 需 LC_ALL=C，本次延伸到 subprocess）。
- 孤兒清理：`skills/neat-freak/SKILL.md.bak-20261110`（零引用、舊版內容已在 git history）→ `git rm`（commit `404f57d9`）。
- `mojibake-repair.py`（無 `--dry-run` 參數，預設即 dry-run；`--root` 可多值）：掃 11,778 md → 0 hits，exit 0。

## Phase 4 — Cron Output
- 總 177 檔，無目錄 >500。免清理。

## Phase 5 — Backup
- `hermes_2026-11-24_030039.tar.gz`（486MB）今日已跑，`last_status=ok`。
- Pattern WWW 回歸驗證：`./.env`、`./Documents/.env`、`./profiles/analysis/.env`、`./profiles/strata/.env` 四檔全在 tarball。

## 未處理
- 82 組 AMBIG 同名群（無 cron 宣告命中，持續列管）。
- canonical↔workspace 35 檔真分歧（無可機械同步者，待 Pigo 裁決）。
