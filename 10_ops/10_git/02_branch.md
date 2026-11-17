# Git 分支管理 — branch / switch / merge / rebase / conflict

## 1. 分支操作（git branch / switch）

分支本质是一个指向 commit 的轻量级指针，创建/切换开销极小。

```bash
# ── 查看分支 ──
git branch                        # 列出本地分支（* 标记当前分支）
git branch -a                     # 列出所有分支（含远程 remotes/origin/xxx）
git branch -v                     # 列出分支 + 最新提交信息
git branch --merged               # 已合并到当前分支的分支（可安全删除）
git branch --no-merged            # 还没合并的分支

# ── 创建分支 ──
git branch feat/login             # 创建分支（不切换）
git switch -c feat/login          # 创建并切换（推荐，Git 2.23+）
git checkout -b feat/login        # 创建并切换（旧写法，功能相同）
git branch feat/login abc1234     # 从指定提交创建分支

# ── 切换分支 ──
git switch main                   # 切换到 main 分支（推荐）
git checkout main                 # 切换（旧写法）
git switch -                      # 切回上一个分支（类似 cd -）

# ── 重命名分支 ──
git branch -m old-name new-name   # 重命名本地分支
git branch -m new-name            # 重命名当前分支

# ── 删除分支 ──
git branch -d feat/login          # 删除已合并的分支（安全删除）
git branch -D feat/login          # 强制删除（未合并也删，慎用）
git push origin --delete feat/login  # 删除远程分支
```

### 实战：开发新功能的完整流程

```bash
# 1. 从 main 创建功能分支
git switch main
git pull                          # 先拉最新代码
git switch -c feat/user-login     # 创建并切换到功能分支

# 2. 开发过程中多次提交
git add src/login.py
git commit -m "feat: 完成登录表单"
git add src/auth.py
git commit -m "feat: 完成密码验证"

# 3. 开发完成，合并前先追赶 main 的进度
git switch main
git pull                          # 拉取最新 main
git switch feat/user-login
git rebase main                   # 把功能分支变基到最新 main 上
# 如果有冲突：解决 → git add → git rebase --continue

# 4. 合并到 main
git switch main
git merge feat/user-login         # 因为刚 rebase 过，这里是快进合并
git push

# 5. 清理功能分支
git branch -d feat/user-login     # 删除本地分支
git push origin --delete feat/user-login  # 删除远程分支（如果有的话）
```

### 实战：紧急修 bug（正在开发别的功能）

```bash
# 正在 feat/xxx 上开发，突然要修 main 上的 bug
git stash -m "feat/xxx 开发中"    # 存起当前改动
git switch main
git pull
git switch -c hotfix/fix-crash    # 从 main 创建修复分支

# 修复 bug
git add src/bug.py
git commit -m "fix: 修复空指针崩溃"
git switch main
git merge hotfix/fix-crash
git push
git branch -d hotfix/fix-crash

# 回到功能分支继续开发
git switch feat/xxx
git stash pop                     # 恢复之前的改动
```

### switch vs checkout

Git 2.23 版本把 `checkout` 的职责拆成了两个命令：

| 功能 | 新命令（推荐） | 旧命令 |
|------|----------------|--------|
| 切换/创建分支 | `git switch` | `git checkout` |
| 恢复文件 | `git restore` | `git checkout -- <file>` |

旧 `checkout` 身兼两职容易混淆，新命令职责更清晰。

## 2. 合并（git merge）

把另一条分支的改动合并到当前分支。

```bash
# ── 基本合并 ──
git switch main                   # 先切到目标分支
git merge feat/login              # 把 feat/login 的改动合并到 main

# ── 合并模式 ──
git merge feat/login              # 默认：能快进就快进，否则创建合并提交
git merge --no-ff feat/login      # 强制创建合并提交（即使能快进），保留分支历史
git merge --ff-only feat/login    # 只允许快进合并，不能快进就报错
git merge --squash feat/login     # 把所有改动压成一次，不自动提交（需手动 commit）

# ── 取消合并 ──
git merge --abort                 # 冲突时放弃合并，回到合并前状态
```

### 实战：用 squash 把功能分支的琐碎提交合成一个

```bash
git switch main
git merge --squash feat/login     # 所有改动合到暂存区，不自动提交
git commit -m "feat: 完成登录功能"  # 手动提交一个干净的提交
git branch -d feat/login
```

### 快进（Fast-Forward）vs 三方合并

```
# ── 快进合并（FF）——目标分支没有新提交 ──
# 合并前：
#   main:  A ─ B
#   feat:  A ─ B ─ C ─ D
# 合并后（main 指针直接前移）：
#   main:  A ─ B ─ C ─ D

# ── 三方合并 ——两边都有新提交 ──
# 合并前：
#   main:  A ─ B ─ E
#   feat:  A ─ B ─ C ─ D
# 合并后（产生合并提交 M）：
#   main:  A ─ B ─ E ─── M
#               └ C ─ D ─┘
```

## 3. 变基（git rebase）

把当前分支的提交"移植"到另一条分支的最新提交之上，让历史成为一条直线。

```bash
# ── 基本用法 ──
git switch feat/login             # 先切到要变基的分支
git rebase main                   # 把 feat/login 的提交挪到 main 最新提交之后

# ── 变基前后对比 ──
# 变基前：
#   main:  A ─ B ─ E
#   feat:  A ─ B ─ C ─ D
# 变基后（C、D 被重新创建为 C'、D'，hash 改变）：
#   main:  A ─ B ─ E
#   feat:  A ─ B ─ E ─ C' ─ D'

# ── 取消变基 ──
git rebase --abort                # 冲突时放弃变基，回到变基前状态

# ── 变基时遇到冲突 ──
# 1. 手动解决冲突文件
# 2. git add <解决后的文件>
# 3. git rebase --continue        # 继续变基下一个提交
# 每个被移植的提交都可能产生冲突，需要逐个解决
```

### merge vs rebase

| 对比 | merge | rebase |
|------|-------|--------|
| 历史 | 保留分支拓扑，有合并提交 | 一条直线，无合并提交 |
| 提交 hash | 不变 | 会变（重新创建提交） |
| 适合 | 公共分支（main）合入功能分支 | 个人分支追赶 main 的进度 |
| 风险 | 安全 | 已 push 的分支 rebase 后需 force push |

**黄金法则**：不要 rebase 已经推送到远程的公共分支。

### 实战：功能分支落后 main 太多，想追上

```bash
# 方式 A：rebase（推荐个人分支，历史干净）
git switch feat/xxx
git fetch origin
git rebase origin/main            # 把自己的提交挪到最新 main 后面
# 冲突逐个解决 → git add → git rebase --continue

# 方式 B：merge（公共分支或多人协作时）
git switch feat/xxx
git merge main                    # 把 main 合并进来，产生合并提交
```

## 4. 冲突解决（Conflict Resolution）

两个分支改了同一个文件的同一部分，Git 无法自动合并时产生冲突。

```bash
# ── 冲突标记 ──
# Git 会在文件里插入冲突标记：
<<<<<<< HEAD
这是当前分支（main）的内容
=======
这是被合并分支（feat/login）的内容
>>>>>>> feat/login

# ── 解决步骤 ──
# 1. 打开冲突文件，删除冲突标记（<<<< ==== >>>>），保留正确内容
# 2. git add <解决后的文件>     # 标记为已解决
# 3. git commit                 # 完成合并提交（merge 时）
#    或 git rebase --continue   # 继续变基（rebase 时）

# ── 用工具解决冲突 ──
git mergetool                     # 打开配置的合并工具（VSCode/vimdiff 等）

# ── 选择某一方的版本 ──
git checkout --ours <file>        # 保留当前分支的版本
git checkout --theirs <file>      # 保留被合并分支的版本
```

### VSCode 冲突解决

VSCode 会高亮冲突区域，在每个冲突块上方显示快捷按钮：
- **Accept Current Change** — 保留当前分支（HEAD）
- **Accept Incoming Change** — 保留被合并分支
- **Accept Both Changes** — 两边都保留
- **Compare Changes** — 并排对比

### 实战：合并时发现冲突，完整处理流程

```bash
git switch main
git merge feat/login
# 输出：CONFLICT (content): Merge conflict in src/auth.py

# 1. 看哪些文件冲突了
git status                        # 冲突文件标记为 "both modified"

# 2. 打开冲突文件，手动解决（删掉 <<<< ==== >>>> 标记，保留正确内容）
# 或用 VSCode 的可视化冲突解决工具

# 3. 标记已解决 + 完成合并
git add src/auth.py               # 标记冲突已解决
git commit                        # 完成合并提交（Git 会自动填充合并信息）

# 如果搞砸了，想放弃这次合并：
git merge --abort                 # 回到合并前的状态
```

## 5. 常用分支工作流

### Git Flow（传统，适合版本发布）

```
main ──────────────────────────── 生产代码
  └─ develop ─────────────────── 开发主线
       ├─ feature/xxx ────────── 功能分支（从 develop 拉，合回 develop）
       ├─ release/1.0 ────────── 发布分支（从 develop 拉，合回 main + develop）
       └─ hotfix/bug ─────────── 热修复（从 main 拉，合回 main + develop）
```

### GitHub Flow（简单，适合持续部署）

```
main ──────────────────────────── 始终可部署
  └─ feat/xxx ────────────────── 功能分支 → PR → Code Review → 合并到 main
```

### Trunk-Based（最简，适合小团队 CI/CD）

```
main ──────────────────────────── 所有人直接往 main 提交（或极短命的分支）
```

