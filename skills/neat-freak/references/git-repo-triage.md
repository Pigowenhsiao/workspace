# Git repo triage — 全機 repo 健檢

「還有甚麼要修理?」的標準掃描程序。目標是把所有 `git status` 異常訊號分成
**真故障**與**預期行為**，只修前者。60 個 repo 量級。

## 掃描

```sh
find /home/x -maxdepth 4 -name .git -not -path '*/node_modules/*' -not -path '*/.venv/*'
```

逐 repo 取事實，一次 batch 跑完，別逐个開 shell：

```sh
git -C $r branch --show-current                      # 空輸出 = detached HEAD
git -C $r status --short | wc -l                      # dirty 數
git -C $r rev-list --left-right --count '@{u}'...HEAD
git -C $r remote -v
git -C $r rev-parse --is-shallow-repository
git -C $r worktree list
find $root -type l -xtype l                          # 破 symlink
```

Python f-string 裡的 `@{u}` 必須寫成 `@{{u}}`，否則被當成 format spec 拋 `NameError`。

## 先排除三個假警報

| 看起來 | 實際 | 怎麼驗 |
|---|---|---|
| detached HEAD + `git branch -r` 全空 → clone 壞了 | shallow clone；或 fetch refspec 只钉一個 tag | `git rev-parse --is-shallow-repository`；`git config --get-all remote.origin.fetch`（`+refs/tags/X:refs/tags/X` = tag-only） |
| `@{u}...HEAD` = `0 0` → 已同步 | `@{u}` 追蹤的可能是 upstream，不是自己的 fork | `git config --get branch.<b>.remote` 才是權威 |
| remote 落後 N commits | 未 fetch 的 ref 是舊值 | 先 `git fetch <remote> -q` 再重算 |

**沒 fetch 過的 remote ref 是快取，不是事實。** 判斷同步狀態前一律先 fetch。
同理：GPU util、磁碟用量這類單次快照也可能是過期代理指標 —— 抽樣多次再下結論。

## 修復決策

- **detached HEAD 上先建 branch 再 commit** —— 否則 commit 變 dangling，
  下一次 checkout 就找不到它。
- **落後 N commits 且含 merge commits → merge，不要 rebase** —— rebase 會把
  merge 压平、把上游拓扑拆成直線。`ort` strategy 通常自動合併成功。
- **分辨「真缺的修復」與「別 SHA 的複本」**：`git cherry HEAD <remote>/<b>` 標 `+`
  = 無等價 commit；再用 `git show <c>:<file> | md5sum` 比兩邊內容確認。
- **合併完驗血脈**：`git merge-base --is-ancestor <c> HEAD` 回 YES 才算真收編。
  `git show --stat` 看的是單一 commit，看不出 merge 收編了什麼。
- **HTTPS remote 無儲存憑證**（`fatal: could not read Username`）→ push 不出去，
  commit 停在本機就是終點。報告時明說，不要混進「已推送」。
- **linked worktree** 用 `git worktree list` 看全貌，別在主 repo 裡推測 branch 歸屬。

## .gitignore hygiene（四條，每條都會咬人）

1. **ignore 目錄前必查 `git ls-files <dir>`** —— 混合目錄（有 tracked 也有產物）
   一律列精確路徑，不寫目錄本身。整目錄 ignore 不會弄掉已 tracked 的檔，
   但會屏蔽目錄內**未來的新檔**。
2. **append 前驗 trailing newline** —— 用 Python 讀 bytes 判 `endswith(b"\n")` 再補。
   靜態 diff 看不出黏行的後果：末行無換行時，新規則會和舊規則黏成一行而失效。
3. **同名目錄要根錨定** —— 寫 `/bench/` 而非 `bench/`。未錨定的 pattern 會連
   `engine/bench/`、`tools/bench/` 一起吃掉，那裡有 tracked 原始碼。
4. **每條都驗證** —— `git check-ignore -v <path>` 看命中哪條規則（含行號），
   再對 tracked 檔跑 `git ls-files --error-unmatch`；誤傷數必須為 0。

Append 用 marker 做冪等（規則字串已存在就跳過），避免重跑時堆疊重複行。

## 殘留的分類，不要批量 ignore

面對一整疊 untracked，先分類再決定：

- **live config**（被 service 實際引用）→ track。用 `systemctl --user cat <unit>`
  或 grep 腳本查出實際路徑，別靠檔名猜。
- **runtime 產物**（log、stderr、snapshot、results 目錄）→ ignore。
- **一次性 script / preset** → track，那是 work 不是垃圾。

## 報告格式

結論先行：幾個 repo、幾個真故障、幾個假警報。
表格給 `repo / branch / dirty / HEAD / remote 可推性`。
**未推送的 commit 獨立列出**，不要混進「已修完」。
