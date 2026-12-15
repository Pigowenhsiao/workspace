# Skill Index Session — 2026-12-15 06:00 CST（第四十九 run，/home/x）

## 結果摘要

五 Phase：Phase 1 vault 乾淨同步＋dangling 清零；Phase 2 memory 合成退回修復（P0/P2 回補、P1 複測日期刷新）；Phase 3 54 檔分歧 superset 分類→3 檔機械同步、51 檔真分歧留裁決；Phase 4 cron output 7 天保留清理 −258 檔/8.4 MB；Phase 5 backup 03:00 已跑。加測：mojibake gate 密封區排除升格＋live 區 56 檔修復、複測 0 hits／exit 0。

## 主要發現

### 1. `5b7bbf20` 合成的第二層 damage：memory 三檔（run 48 只修了 neat-freak 自身 51 檔）

- 實測：canonical `P0-core.md` ≡ `dee6cef8`（merge 前 origin/main）逐字節 IDENTICAL；Agent repo P0 ≡ `5eb1af15`（branch 狀態）→ 合成取 branch 側 P0，canonical 的 112 行（mojibake 修復規則、Pattern TTT/XXXX、Vault 路徑四條）全失。P2 同型：canonical＝清理後空檔版；Agent repo＝2026-04 事件版（11 條）。
- 修復：P0/P2 以 canonical 單向回補（cp）；P1 兩副本＝MMMM 並陳 superset → 只刷新複測日期 2026-12-14→2026-12-15（三項工具實測：himalaya／xurl／gmail_app_password 全不存在、7 job 無 mail-triage）。
- 語意衝突點隨 P0 回補解決：canonical 同時列 x-note（KAW ✅ 2026-09-26）與 x-agent、vault-knowledge 無 cron 排程——本機磁碟實測 x-note 兩樹都在、7 job 無 vault-knowledge → canonical 口徑正確；branch 版「x-note 已刪除／cron 每日 8:30」為過期事實。

### 2. handoffs 第三次斷鏈：合成刪 21 檔（canon 20＋repo-only 1）

- HEAD 39 檔 vs canonical 42 檔：only-in-canon 20（`neat-freak_2026-10-22`…`10-30` 十九份＋`finance-cron_2026-11-13`）＝合成 side-effect（branch 側較早刪、合成取 branch）→ 自 canonical cp 回補；`neat-freak_2026-11-20.md` 為 repo-only（canon 無）→ 自 `5b7bbf20^` checkout 回補。
- only-in-head 17 檔（`07-16`…`07-30`、`11-17_1600`、`11-30_1200`、`finance-cron_07-2x`、`daily-news_2026-06-10`）＝另一主機（/home/pigo）與更早歷史的 handoff → **保留**（repo＝跨主機聯集，MMMM 同構）。
- 終態：handoffs 60 檔（22 shared＋20 canon 回補＋17 head 保留＋1 git 回補）。

### 3. Phase 3 五十四檔分歧的 superset 分類（Pattern TTT 複測）

- 可機械同步 3：`darwin-skill/SKILL.md`、`weather/SKILL.md`（workspace 嚴格超集：ws 多 `triggers:` frontmatter 3 行 → 同步至 canonical）；`aihot/SKILL.md`（canonical 嚴格超集：多「所有輸出內容必須使用繁體中文」1 行 → 同步至 workspace）。
- 真分歧 51：x-note ×21、Readme.md 家族 ×11、SKILL.md ×13、llm-wiki references ×3、其他 ×3——兩側皆有獨有行、old-path 標記稀少（非舊 branch 狀態殘留）→ 留人工裁決。分歧總數 29（11-02）→34（11-03）→51，與 x-note 平台遷移、規格版 vs 精簡版並存一致。
- 分類器：`scripts/classify-skill-diff.py`（本輪由 scratch 升格；superset 測試，Pattern TTT 判定法）。

### 4. cron output 保留期清理首次實際執行

- dry-run 258 檔/8.4 MB → 實跑：七目錄各刪 >7 天檔（`539040a91ad2` −33 檔/7.9 MB 最大宗）、root-level −15。各目錄原 ≤50 檔、未觸及 SKILL.md 的 500 檔門檻——**7 天保留期規則才是實際閥門**，500 檔門檻形同虚設。

### 5. 其他

- Vault：工作樹乾淨、與 origin/main 同步；`git-dangling-cleanup.sh` → fsck 零 dangling（9 個 reflog-only objects 清除）。
- Agent repo fsck（plain）零輸出＝無 dangling；`--unreachable --no-reflogs` 的 8 筆仍被 reflog 引用（merge 恢復點），不動。392 loose／33 prune-packable 為常態。
- 兩個 neat-freak cron：`539040a91ad2`（五 Phase，06:00/18:00，本 run）與 `b27de85df4a3`（auto-sync，00:00/12:00，vault/inbox 掃描、無 run 編號）職責不同 → 非 MECE 違反，維持。
- backup：`89c411611e6d` 今日 03:00:46 成功（保留 30 天），本次不需加跑。

### 6. mojibake gate：密封區排除＋live 區 56 檔修復（加測）

- 首跑 **91 hits／14,538 檔**（run 47 同 gate 為 0 hits／12,889 檔）——run 47 量測在 PR #4 merge **之前**；merge 匯入 branch snapshot ~1,600 檔（`_dead-skills/`、`_archived/`、`finance-skill-pack/`、`*_revived/` 等）帶入 legacy mojibake。canonical 樹 0 hits、本輪新檔全-clean。
- 91 hits 分解：密封區 35（`_dead-skills` ×25、`_archived` ×9、`Unused_Codex_Skills` ×1）＋live 區 56。
- 處置：`SKIP_DIRS` 新增三個密封區（沿 Pattern 11-04「封存區不修」先例；docstring 同步更新）；live 區 `--apply` 修復 **56 檔**（knowledge-vault ×16、finance-skill-pack ×13、matt-writing-research-lab ×10、nuwa-skill ×4、browser-web-social／vault-check／git-devops／science-data 各 ×2、darwin-skill/README ×1、inbox-check_revived ×1、media-documents ×1、ppt-master-v2_revived ×2）。
- 複測 dry-run：**0 hits／exit 0**（掃描量 11,640 檔）。注意 gate hit 語意＝「存在可安全修復的行」——ftfy 上限殘留（如 nuwa 2784→882）因 `_is_real_mojibake` 守衛不計 hit，故 apply 後必歸零；「91→0」＝可安全修復的全修了，非全部修好。

## 驗證指令

```bash
# P0 回補驗證（應無輸出）
diff ~/.hermes/memory/P0-core.md ~/Documents/Agent/memory/P0-core.md
# handoffs 終態（應 60）
ls ~/Documents/Agent/memory/handoffs/ | wc -l
# vault dangling（應無輸出）
git -C ~/Documents/Pigo_Obsidian fsck --unreachable --no-reflogs | head
# 3 檔機械同步驗證（應全無輸出）
diff ~/.hermes/skills/darwin-skill/SKILL.md ~/Documents/Agent/skills/darwin-skill/SKILL.md
diff ~/.hermes/skills/weather/SKILL.md ~/Documents/Agent/skills/weather/SKILL.md
diff ~/.hermes/skills/aihot/SKILL.md ~/Documents/Agent/skills/aihot/SKILL.md
# cron output 檔數（各目錄應只剩近 7 天）
for d in ~/.hermes/cron/output/*/; do echo "$(ls "$d" | wc -l) $d"; done
# mojibake gate（應 found 0、exit 0）
/usr/bin/python3 ~/.hermes/skills/neat-freak/scripts/mojibake-repair.py | tail -1
```
