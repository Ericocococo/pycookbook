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
