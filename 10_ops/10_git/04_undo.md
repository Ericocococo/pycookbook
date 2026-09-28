# Git 撤销回退 — restore / reset / revert / stash / clean / reflog

撤销是 Git 里最容易混淆的部分。核心原则：**搞清楚要撤的东西在哪一区（工作区 / 暂存区 / 提交历史），再选对应的命令。**

## 速查决策表

| 我想… | 命令 | 影响范围 |
|--------|------|----------|
| 丢弃工作区某文件的改动 | `git restore <file>` | 工作区 |
| 取消暂存（add 了想撤回） | `git restore --staged <file>` | 暂存区 → 工作区 |
| 回退最近 N 次提交，保留改动 | `git reset --soft HEAD~N` | 提交历史 |
| 回退最近 N 次提交，改动回到工作区 | `git reset HEAD~N` | 提交历史 + 暂存区 |
| 回退最近 N 次提交，彻底丢弃改动 | `git reset --hard HEAD~N` | 全部三区 |
| 撤销某次提交但保留历史 | `git revert <commit>` | 新增一个反向提交 |
| 临时存起改动，稍后恢复 | `git stash` / `git stash pop` | 工作区 + 暂存区 |
| 删除未跟踪的文件 | `git clean -fd` | 工作区 |

## 1. 恢复文件（git restore）

Git 2.23+ 新增，替代旧的 `git checkout -- <file>`。

```bash
# ── 丢弃工作区改动（还没 add）──
git restore <file>                # 用暂存区的版本覆盖工作区（丢弃修改）
git restore .                     # 丢弃所有文件的工作区改动
git restore --source=HEAD~2 <file>  # 用某次提交的版本覆盖工作区

# ── 取消暂存（add 了想撤回，改动保留在工作区）──
git restore --staged <file>       # 把文件从暂存区移回工作区（不丢内容）
git restore --staged .            # 全部取消暂存

# ── 同时操作两个区 ──
git restore --staged --worktree <file>  # 取消暂存 + 丢弃工作区改动（等效于 checkout）
```

## 2. 重置（git reset）

移动 HEAD 和分支指针到指定提交。三种模式影响不同的区。

```bash
# ── --soft：只回退提交，改动保留在暂存区 ──
git reset --soft HEAD~1           # 撤回最近一次提交，改动还在暂存区，可以重新 commit
# 用途：想修改提交信息或追加改动时

# ── --mixed（默认）：回退提交 + 取消暂存，改动保留在工作区 ──
git reset HEAD~1                  # 撤回提交，改动回到工作区（未 add 状态）
git reset HEAD~3                  # 撤回最近 3 次提交

# ── --hard：回退提交 + 清空暂存区 + 丢弃工作区改动 ──
git reset --hard HEAD~1           # 彻底回到上一次提交的状态（改动全丢，慎用！）
git reset --hard origin/main      # 让本地 main 和远程完全一致
```

### reset 三模式对比图

```
                     提交历史    暂存区     工作区
                     ────────   ────────   ────────
git reset --soft      ← 回退    保留        保留
git reset --mixed     ← 回退    ← 清空      保留
git reset --hard      ← 回退    ← 清空      ← 清空
```

### HEAD~ 和 HEAD^ 的区别

```bash
HEAD~1   # 上一个提交（第一个父提交）
HEAD~2   # 上两个提交
HEAD~3   # 上三个提交
# HEAD~ 沿着第一个父提交链往回走

HEAD^1   # 第一个父提交（同 HEAD~1）
HEAD^2   # 第二个父提交（只有合并提交才有，指向被合并的分支）
# HEAD^ 选择合并提交的不同父节点

# 日常用 HEAD~N 就够了
```

## 3. 撤销提交（git revert）

创建一个新提交，内容是指定提交的**反向操作**。不改变历史，安全用于公共分支。

```bash
git revert <commit>               # 撤销某次提交（会弹出编辑器写提交信息）
git revert <commit> --no-edit     # 撤销，直接使用默认提交信息
git revert HEAD                   # 撤销最近一次提交
git revert HEAD~2..HEAD           # 撤销最近两次提交（从新到旧逐个反向）

# ── 撤销合并提交 ──
git revert -m 1 <merge-commit>   # -m 1 指定保留第一个父提交（通常是 main 分支）
                                  # 合并提交有两个父节点，必须用 -m 指定

# ── 取消 revert ──
git revert --abort                # 冲突时放弃 revert
```

### reset vs revert

| 对比 | reset | revert |
|------|-------|--------|
| 方式 | 移动分支指针（删掉提交） | 新增一个反向提交 |
| 历史 | 改写历史 | 保留历史 |
| 适合 | 本地分支、还没 push 的提交 | 公共分支、已 push 的提交 |
| 安全性 | 需要 force push | 正常 push |

## 4. 暂存（git stash）

临时保存工作区和暂存区的改动，让工作区恢复干净。适合临时切分支或拉代码。

```bash
# ── 基本用法 ──
git stash                         # 存起所有已跟踪文件的改动
git stash -u                      # 同时存起未跟踪文件（untracked）
git stash -m "正在写登录页"       # 带描述信息，方便识别

# ── 恢复 ──
git stash pop                     # 恢复最近一次 stash 并从列表中删除
git stash apply                   # 恢复最近一次 stash 但保留在列表中（可重复 apply）
git stash pop stash@{2}           # 恢复指定编号的 stash

# ── 查看 ──
git stash list                    # 列出所有 stash（编号 + 分支 + 描述）
git stash show                    # 查看最近 stash 的改动摘要
git stash show -p                 # 查看最近 stash 的完整 diff
git stash show stash@{1}         # 查看指定 stash

# ── 清理 ──
git stash drop                    # 删除最近一次 stash
git stash drop stash@{2}         # 删除指定 stash
git stash clear                   # 清空所有 stash（慎用）

# ── 从 stash 创建分支 ──
git stash branch new-branch       # 从 stash 时的提交创建新分支并恢复 stash
                                  # 适合 stash 后 main 已有新提交、恢复可能冲突时
```

## 5. 清理（git clean）

删除工作区中未跟踪的文件（`git status` 里 `??` 标记的）。

```bash
# ── 预览（dry run，强烈建议先跑这个）──
git clean -n                      # 显示会被删除的文件，但不真删
git clean -nd                     # 显示会被删除的文件和目录

# ── 执行删除 ──
git clean -f                      # 删除未跟踪的文件（-f = force，必须加）
git clean -fd                     # 删除未跟踪的文件和空目录
git clean -fdx                    # 连 .gitignore 忽略的文件也删（构建产物/缓存等）
                                  # 慎用！会删掉 __pycache__、.venv、node_modules 等
```

## 6. 引用日志（git reflog）

Git 的"后悔药"——记录 HEAD 的每一次移动，即使 reset --hard 也能找回。

```bash
git reflog                        # 查看 HEAD 的移动历史
git reflog show main              # 查看 main 分支指针的移动历史

# 输出示例：
# abc1234 HEAD@{0}: commit: feat: 新增功能
# def5678 HEAD@{1}: reset: moving to HEAD~1
# ghi9012 HEAD@{2}: commit: fix: 修复bug
# ...

# ── 找回被 reset 掉的提交 ──
git reflog                        # 找到目标提交的 hash
git reset --hard <hash>           # 恢复到那个提交

# ── 找回被删除的分支 ──
git reflog                        # 找到分支最后一次出现的 hash
git branch recover-branch <hash>  # 基于该 hash 重新创建分支

# reflog 默认保留 90 天，过期后会被 gc 清理
```

## 7. 典型场景速查

```bash
# ── "刚 commit 了，发现少加了一个文件" ──
git add forgotten-file.py
git commit --amend --no-edit      # 追加到上次提交（只限本地未 push）

# ── "刚 commit 了，提交信息写错了" ──
git commit --amend -m "正确的信息"

# ── "改了一堆还没 commit，想全部丢掉" ──
git restore .                     # 丢弃所有工作区改动
git clean -fd                     # 删除未跟踪文件

# ── "add 了不该加的文件" ──
git restore --staged secret.env   # 从暂存区移除（文件还在磁盘上）

# ── "commit 了但还没 push，想撤回" ──
git reset --soft HEAD~1           # 提交撤回，改动保留在暂存区

# ── "push 了错误的提交到公共分支" ──
git revert HEAD                   # 创建反向提交（不改历史，安全）
git push

# ── "reset --hard 搞丢了重要代码" ──
git reflog                        # 找到丢失提交的 hash
git reset --hard <hash>           # 恢复
```
