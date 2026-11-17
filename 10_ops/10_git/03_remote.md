# Git 远程协作 — remote / push / pull / fetch / upstream

## 1. 远程仓库管理（git remote）

`remote` 是远程仓库的本地别名，`origin` 是 `git clone` 时自动创建的默认名字。

```bash
# ── 查看远程 ──
git remote                        # 列出远程名称
git remote -v                     # 列出远程名称 + URL（fetch 和 push 各一行）

# ── 添加远程 ──
git remote add origin <url>       # 添加远程（init 的仓库需要手动加）
git remote add upstream <url>     # 添加上游仓库（fork 场景常用）

# ── 修改远程 ──
git remote rename origin old-origin   # 重命名
git remote set-url origin <new-url>   # 修改 URL（比如 HTTPS 换 SSH）
git remote remove upstream            # 删除远程

# ── 查看远程详情 ──
git remote show origin            # 显示远程分支、跟踪关系、过时分支等详细信息
```

### 实战：本地新建仓库，首次推送到 GitHub/Gitee

```bash
# 1. 本地初始化
git init
git add .
git commit -m "feat: 项目初始化"

# 2. GitHub/Gitee 上创建空仓库（不要勾选 README/LICENSE）

# 3. 关联远程并推送
git remote add origin git@github.com:yourname/repo.git
git push -u origin master         # -u 设置跟踪关系，之后 git push 就够了
```

### HTTPS vs SSH

| 协议 | URL 格式 | 认证方式 |
|------|----------|----------|
| HTTPS | `https://github.com/user/repo.git` | 用户名+密码/Token（每次输入或用凭证管理器） |
| SSH | `git@github.com:user/repo.git` | SSH 密钥（配置一次，后续免密） |

```bash
# ── 切换远程 URL 协议 ──
git remote set-url origin git@github.com:user/repo.git    # HTTPS → SSH
git remote set-url origin https://github.com/user/repo.git  # SSH → HTTPS
```

## 2. 推送（git push）

把本地提交推送到远程仓库。

```bash
# ── 基本推送 ──
git push                          # 推送当前分支到已设置的上游（upstream）
git push origin main              # 推送 main 分支到 origin

# ── 首次推送新分支 ──
git push -u origin feat/login     # -u = --set-upstream，推送并设置跟踪关系
                                  # 之后 git push/pull 就不用再指定 origin feat/login

# ── 强制推送（危险）──
git push --force                  # 覆盖远程历史（rebase/amend 后需要）
git push --force-with-lease       # 安全版强推：如果远程有别人新提交则拒绝（推荐）

# ── 推送标签 ──
git push origin v1.0              # 推送单个标签
git push origin --tags            # 推送所有本地标签

# ── 删除远程分支 ──
git push origin --delete feat/login   # 删除远程的 feat/login 分支
```

### 实战：把本地多个提交整理成一个再推送

```bash
# 假设本地有 3 个小提交，想合成一个干净的提交再推
git reset --soft HEAD~3           # 回退 3 次提交，改动保留在暂存区
git commit -m "feat: 完成用户注册功能"
git push                          # 如果之前已推过，需要 git push --force-with-lease
```

### 实战：推送被拒绝（远程有别人的新提交）

```bash
git push
# 输出：rejected（远程有别人的新提交）

# 方式 A：pull 合并再推（简单，但产生合并提交）
git pull
git push

# 方式 B：pull --rebase 再推（历史更干净）
git pull --rebase                 # 把自己的提交挪到别人提交后面
git push
```

### --force vs --force-with-lease

```
# --force：无条件覆盖远程
#   远程: A ─ B ─ C（同事 push 了 C）
#   本地: A ─ B ─ D
#   force push 后远程变成: A ─ B ─ D（同事的 C 丢了！）

# --force-with-lease：有保护的覆盖
#   如果远程比你上次 fetch 时多了新提交（别人 push 了），push 会被拒绝
#   需要先 pull 合并再推，不会悄悄覆盖别人的工作
```

## 3. 拉取（git pull / fetch）

```bash
# ── git fetch：只下载，不合并 ──
git fetch                         # 下载 origin 的所有更新（分支/标签）
git fetch origin                  # 同上，显式指定远程
git fetch --all                   # 下载所有远程的更新
git fetch --prune                 # 下载更新 + 清理本地已不存在于远程的分支引用

# ── git pull：下载 + 合并（fetch + merge）──
git pull                          # 拉取当前分支的远程更新并合并
git pull origin main              # 拉取 origin/main 并合并到当前分支
git pull --rebase                 # 拉取 + 变基（代替默认的 merge，历史更干净）
git pull --ff-only                # 只允许快进，有分叉就报错（最安全）

# ── fetch vs pull ──
# fetch：安全，只下载到 origin/xxx，不改工作区，你可以 diff 看看再决定
# pull：方便，一步到位，但可能产生冲突或意外的合并提交
```

### 推荐工作流：fetch → diff → merge

```bash
git fetch origin                        # 1. 下载远程更新
git log HEAD..origin/main --oneline     # 2. 看看远程比本地多了哪些提交
git diff HEAD origin/main               # 3. 看看具体改了什么
git merge origin/main                   # 4. 确认没问题再合并
```

### 实战：拉取远程代码，发现和本地冲突

```bash
git pull
# 输出：CONFLICT，说明远程和本地改了同一个文件

# 1. 看冲突文件
git status

# 2. 解决冲突（编辑文件，删掉冲突标记）
# 3. 完成
git add <冲突文件>
git commit                        # 产生合并提交
git push                          # 推送合并结果
```

## 4. 上游跟踪（Upstream Tracking）

本地分支可以"跟踪"一个远程分支，设置后 `git push/pull` 不用每次指定远程和分支名。

```bash
# ── 设置跟踪 ──
git push -u origin feat/login     # 推送时顺便设置（最常用）
git branch -u origin/main         # 让当前分支跟踪 origin/main
git branch -u origin/main main    # 让本地 main 跟踪 origin/main

# ── 查看跟踪关系 ──
git branch -vv                    # 列出所有分支 + 跟踪的远程分支 + 领先/落后几个提交

# 输出示例：
#   feat/login abc1234 [origin/feat/login: ahead 2] 最新提交信息
#   * main     def5678 [origin/main] 最新提交信息

# ── 取消跟踪 ──
git branch --unset-upstream       # 取消当前分支的上游跟踪
```

## 5. Fork 工作流

在 GitHub 上为开源项目贡献代码的标准流程。

```bash
# ── 初始设置 ──
# 1. GitHub 上 fork 原仓库到自己账号
# 2. 克隆自己的 fork
git clone git@github.com:YOUR-NAME/repo.git
cd repo
# 3. 添加原仓库为 upstream
git remote add upstream git@github.com:ORIGINAL-OWNER/repo.git

# ── 同步上游更新 ──
git fetch upstream                        # 下载原仓库的最新代码
git switch main
git merge upstream/main                   # 把原仓库的 main 合并到本地 main
git push origin main                      # 推送到自己的 fork

# ── 提交 PR ──
git switch -c fix/typo                    # 从最新 main 创建功能分支
# ... 改代码、提交 ...
git push -u origin fix/typo               # 推送到自己的 fork
# 在 GitHub 上从 YOUR-NAME/repo:fix/typo 向 ORIGINAL-OWNER/repo:main 发起 PR
```

## 6. 清理远程引用

```bash
# ── 远程分支已删除，本地引用还在 ──
git fetch --prune                 # 清理已不存在于远程的本地引用
git remote prune origin           # 同上，只清理 origin

# ── 查看过时的远程跟踪分支 ──
git branch -a                     # 看 remotes/origin/ 下有没有远程已删除的分支
git branch -r --merged main       # 已合并到 main 的远程分支（可以清理）
```

