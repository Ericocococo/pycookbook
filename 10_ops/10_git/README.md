# Git — 版本控制命令速查

Git 是分布式版本控制系统，追踪文件变更、协调多人协作。
本目录按功能分文件记录常用命令语法，适合日常开发速查。

| 文件 | 内容 |
|------|------|
| [01_basic.md](01_basic.md) | 基础操作：config / init / clone / add / commit / status / log / diff |
| [02_branch.md](02_branch.md) | 分支管理：branch / switch / merge / rebase / conflict |
| [03_remote.md](03_remote.md) | 远程协作：remote / push / pull / fetch / upstream |
| [04_undo.md](04_undo.md) | 撤销回退：restore / reset / revert / stash / clean / reflog |
| [05_advanced.md](05_advanced.md) | 进阶操作：tag / cherry-pick / bisect / submodule / worktree / blame |
| [06_team_workflow.md](06_team_workflow.md) | 企业协作实战：三级分支（dev_wj→dev→master）+ submodule 多仓库指针协作 |

## 核心概念

| 概念 | 一句话 |
|------|--------|
| ★ 工作区（Working Directory） | 你在磁盘上看到并编辑的文件 |
| ★ 暂存区（Staging Area / Index） | `git add` 后、`git commit` 前的中间层，决定哪些改动进入下次提交 |
| ★ 本地仓库（Local Repository） | `.git/` 目录，存放所有提交历史和分支信息 |
| ★ 远程仓库（Remote Repository） | GitHub/GitLab 等服务器上的仓库副本 |
| ★ HEAD | 当前所在提交的指针，通常指向当前分支的最新提交 |
| ★ commit（提交） | 一个不可变的快照，包含文件状态 + 作者 + 时间 + 父提交指针 |
| ★ branch（分支） | 指向某个 commit 的可移动指针，`git branch foo` 只是创建一个指针 |
| ★ merge（合并） | 把两条分支的改动合到一起，产生一个有两个父提交的合并提交 |
| rebase（变基） | 把当前分支的提交"搬到"另一条分支顶端，历史变成一条直线 |
| remote（远程） | 远程仓库的别名，默认 `origin` 指向 `git clone` 时的源地址 |

## 三区流转速查

```
 工作区           暂存区           本地仓库          远程仓库
   │                │                │                │
   │──git add─────→│                │                │
   │                │──git commit──→│                │
   │                │                │──git push────→│
   │                │                │←─git fetch────│
   │←───────────git pull（fetch + merge）────────────│
   │                │                │                │
   │←─git restore──│                │                │  # 丢弃工作区改动
   │                │←─restore --staged──│           │  # 取消暂存（HEAD→暂存区）
   │←─────────git reset HEAD~1──────│                │  # 回退提交
```

## 最常用命令速查

> ★ = 每天都用，☆ = 经常用

```bash
# ── 初始化 ──
git init                          # 当前目录初始化为仓库
git clone <url>                   # ★ 克隆远程仓库

# ── 日常三板斧（★★★ 最高频）──
git status                        # ★ 看工作区/暂存区状态
git add <file>                    # ★ 暂存指定文件
git commit -m "type: 描述"        # ★ 提交暂存区内容

# ── 查看历史 ──
git log --oneline -10             # ★ 最近 10 条提交（单行）
git diff                          # ★ 工作区 vs 暂存区
git diff --staged                 # ☆ 暂存区 vs 最新提交

# ── 分支 ──
git branch                        # ★ 列出本地分支
git switch -c feat/xxx            # ★ 创建并切换新分支
git merge feat/xxx                # ☆ 合并分支到当前

# ── 远程 ──
git push                          # ★ 推送到远程
git pull                          # ★ 拉取并合并远程改动

# ── 撤销 ──
git restore <file>                # ☆ 丢弃工作区改动
git restore --staged <file>       # ☆ 取消暂存（不丢内容）
git stash                         # ☆ 临时存起所有改动
git stash pop                     # ☆ 恢复最近一次 stash
```

## 常用场景联合操作速查

> 多个命令组合使用的真实场景，详细步骤见各文件对应小节。

| 场景 | 命令组合 | 详见 |
|------|----------|------|
| 改完代码 → 查看 → 提交 → 推送 | `status` → `diff` → `add` → `diff --staged` → `commit` → `push` | [01_basic.md](01_basic.md) |
| 只提交文件里的部分改动 | `add -p` → `diff --staged` → `commit` | [01_basic.md](01_basic.md) |
| 改错分支了，挪到正确分支 | `stash` → `switch` → `stash pop` | [01_basic.md](01_basic.md) |
| 开发新功能完整流程 | `switch -c` → 多次 `commit` → `rebase main` → `merge` → 清理分支 | [02_branch.md](02_branch.md) |
| 紧急修 bug（正在开发别的功能） | `stash` → `switch main` → 修复 → `merge` → `switch` 回来 → `stash pop` | [02_branch.md](02_branch.md) |
| 合并冲突完整处理 | `merge` → `status`（看冲突） → 编辑 → `add` → `commit` | [02_branch.md](02_branch.md) |
| 本地仓库首次推送到远程 | `init` → `add` → `commit` → `remote add` → `push -u` | [03_remote.md](03_remote.md) |
| 先看远程改了什么再合并 | `fetch` → `log HEAD..origin/main` → `diff` → `merge` | [03_remote.md](03_remote.md) |
| 多个小提交合成一个再推 | `reset --soft HEAD~N` → `commit` → `push` | [03_remote.md](03_remote.md) |
| 推送被拒绝（远程有新提交） | `pull --rebase` → `push` | [03_remote.md](03_remote.md) |
| 提交了发现少加文件 | `add` → `commit --amend --no-edit` | [04_undo.md](04_undo.md) |
| commit 了想撤回 | `reset --soft HEAD~1` | [04_undo.md](04_undo.md) |
| push 了错误提交到公共分支 | `revert HEAD` → `push` | [04_undo.md](04_undo.md) |
| reset --hard 搞丢了代码 | `reflog` → `reset --hard <hash>` | [04_undo.md](04_undo.md) |
| 三级分支协作（个人→dev→master） | 完整循环：开工拉取 → 开发 → 吸收 dev → 合并上行 | [06_team_workflow.md](06_team_workflow.md) |
| 公共库 submodule 改代码 + 升级指针 | 子模块 `commit/push` → 父仓库 `add 子模块` → `commit` | [06_team_workflow.md](06_team_workflow.md) |
