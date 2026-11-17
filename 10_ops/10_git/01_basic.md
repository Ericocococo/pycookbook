# Git 基础操作 — config / init / clone / add / commit / status / log / diff

## 1. 配置（git config）

Git 配置分三级，优先级从高到低：仓库级 > 用户级 > 系统级。

```bash
# ── 用户信息（必须设置，每次提交都会记录）──
git config --global user.name "Zhang San"
git config --global user.email "zhangsan@example.com"

# ── 仓库级覆盖（只在当前仓库生效，优先级高于 global）──
git config user.name "Zhang San"
git config user.email "zhangsan@company.com"

# ── 查看配置 ──
git config --list                 # 所有生效配置
git config --list --show-origin   # 带来源文件路径，方便定位
git config user.name              # 查看单项

# ── 常用全局配置 ──
git config --global core.editor "code --wait"   # 用 VSCode 做编辑器
git config --global core.autocrlf true          # Windows: 提交时 CRLF→LF，检出时 LF→CRLF
git config --global core.autocrlf input         # macOS/Linux: 提交时 CRLF→LF，检出不转换
git config --global init.defaultBranch main     # 新仓库默认分支名改为 main
git config --global pull.rebase true            # pull 时用 rebase 代替 merge（历史更干净）

# ── 别名（alias）——给长命令起短名 ──
git config --global alias.st status
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.lg "log --oneline --graph --all"
# 用法：git st = git status，git lg = 一行带图的全分支日志
```

### 配置文件位置

| 级别 | Windows | Linux / macOS | 命令参数 | 备注 |
|------|---------|---------------|----------|------|
| 系统级 | `<Git安装目录>\etc\gitconfig` | `/etc/gitconfig` | `--system` | Git 安装时自动生成的底层默认值（换行符转换 `core.autocrlf`、凭证管理器 `credential.helper`、LFS 过滤器、SSL 后端等），对本机所有用户生效，很少手动改 |
| ★ 用户级 | `C:\Users\<用户名>\.gitconfig` | `~/.gitconfig` 或 `~/.config/git/config` | `--global` | **日常最常改的**：用户身份（`user.name`/`user.email`）、命令别名（`alias`）、编辑器（`core.editor`）、pull 策略等，对当前操作系统用户的所有仓库生效 |
| 仓库级 | `.git\config`（仓库根目录下） | `.git/config`（仓库根目录下） | `--local`（默认） | 只对当前仓库生效，优先级最高。典型用途：工作仓库用公司邮箱覆盖个人邮箱、单个项目的特殊配置 |

```bash
# 不确定文件在哪？用 --show-origin 直接看
git config --list --show-origin   # 每行显示配置值 + 来源文件的完整路径
# Windows 系统级路径取决于 Git 安装位置，如 D:/Program Files/Git/etc/gitconfig
```

### 实际配置示例

一个典型的用户级配置文件（`~/.gitconfig`）长这样：

```ini
[user]
    name = wj
    email = 296348304@qq.com
[windows]
    appendAtomically = false
[credential "https://gitee.com"]
    provider = generic
```

| 配置项 | 含义 | 来源 |
|--------|------|------|
| `user.name = wj` | 每次 `git commit` 记录的作者名 | 自己设的 |
| `user.email = 296348304@qq.com` | 每次 `git commit` 记录的作者邮箱，GitHub/Gitee 靠这个关联账号 | 自己设的 |
| `windows.appendAtomically = false` | 关闭 Windows 原子追加写入，避免某些文件系统的锁文件问题 | Git for Windows 自动设的 |
| `credential "https://gitee.com" provider = generic` | Gitee 的凭证认证用通用方式，不走 Windows 凭证管理器（密码/Token 需单独管理） | 首次使用 Gitee 时自动生成 |

> 前两条是必须手动设的（`git config --global user.name/email`），后两条一般是安装或首次使用时自动生成的。

### 实战：新电脑装完 Git 后的首次配置

```bash
# 1. 设置身份（必须）
git config --global user.name "wj"
git config --global user.email "296348304@qq.com"

# 2. Windows 换行符（Windows 必设）
git config --global core.autocrlf true

# 3. 设几个顺手的别名
git config --global alias.st status
git config --global alias.lg "log --oneline --graph --all"

# 4. 验证
git config --list --show-origin   # 确认生效
```

## 2. 初始化（git init / clone）

```bash
# ── 从零开始 ──
git init                          # 在当前目录创建 .git/，变成一个 Git 仓库
git init my-project               # 创建 my-project/ 目录并初始化

# ── 从远程克隆 ──
git clone <url>                   # 克隆到当前目录下的同名文件夹
git clone <url> my-folder         # 克隆并重命名目录
git clone --depth 1 <url>         # 浅克隆：只拉最新一次提交（省时间/空间）
git clone --branch v2.0 <url>     # 克隆并直接切到指定分支/标签
```

### 实战：从零创建一个新项目并推送到 Gitee

```bash
# 1. 创建项目目录
mkdir my-project && cd my-project

# 2. 初始化 + 写点东西 + 首次提交
git init
echo "# My Project" > README.md
git add README.md
git commit -m "feat: 项目初始化"

# 3. Gitee 上创建同名空仓库（不勾选 README/LICENSE）
# 4. 关联远程并推送
git remote add origin git@gitee.com:yourname/my-project.git
git push -u origin master
```

### 实战：克隆一个大型仓库（只要最新代码，不要历史）

```bash
git clone --depth 1 https://github.com/torvalds/linux.git
# 完整历史几个 G，浅克隆只拉最新快照，几分钟搞定
```

## 3. 暂存（git add）

`git add` 把工作区的改动放入暂存区（staging area），为下次 commit 做准备。

```bash
git add <file>                    # 暂存单个文件
git add file1.py file2.py         # 暂存多个文件
git add src/                      # 暂存整个目录下的所有改动
git add .                         # 暂存当前目录下所有改动（新增+修改+删除）
git add -A                        # 暂存整个仓库的所有改动（同 git add --all）
git add -u                        # 只暂存已跟踪文件的修改和删除，不包括新增文件
git add -p                        # 交互式暂存：逐块（hunk）选择要暂存的改动

# ── 注意 ──
# git add . 和 git add -A 的区别：
#   git add .   → 只处理当前目录及子目录
#   git add -A  → 处理整个仓库（不管当前在哪个目录）
```

### 实战：只提交文件里的部分修改

```bash
# 同一个文件里改了两处，但只想提交其中一处
git add -p src/main.py            # 交互式暂存：逐块选择
                                  # y=暂存这块 n=跳过 s=拆更小 q=退出
git diff --staged                 # 确认选对了
git commit -m "fix: 修复登录验证逻辑"
# 剩余没暂存的改动还在工作区，下次再提交
```

## 4. 提交（git commit）

```bash
git commit -m "feat: 新增用户注册"            # 一行提交信息
git commit                                    # 打开编辑器写详细提交信息（推荐大改动时用）
git commit -a -m "fix: 修复空指针"            # -a = 自动 add 所有已跟踪文件的修改（不含新增）
git commit --amend -m "fix: 修正提交信息"     # 修改最近一次提交的信息（会改变 commit hash）
git commit --amend --no-edit                  # 追加改动到上次提交，不改提交信息
git commit --allow-empty -m "ci: 触发流水线"  # 空提交（无文件改动，常用于触发 CI）

# ── 提交信息格式（conventional commits）──
# <type>: <描述>
# 例：feat: 新增子命令示例
# 详见 CONVENTIONS.md "Git 提交信息" 章节
```

### amend 注意事项

- `--amend` 会**替换**最近一次提交（改变 hash），不是在后面追加
- 如果该提交已经 push 到远程，amend 后需要 `git push --force`（危险，会覆盖别人的代码）
- 只 amend 还没 push 的本地提交，是安全的

### 实战：从改代码到提交的完整流程

```bash
# 1. 改完代码，先看改了什么
git status                        # 看哪些文件变了
git diff                          # 看具体改了什么内容

# 2. 暂存要提交的文件
git add src/main.py src/utils.py  # 只加要提交的文件（不用 git add .）

# 3. 再确认一次暂存区内容
git diff --staged                 # 确认要提交的改动
git status                        # 确认没漏、没多

# 4. 提交
git commit -m "feat: 新增用户注册功能"

# 5. 推送到远程
git push
```

### 实战：改完代码发现改错分支了

```bash
git stash                         # 先存起改动
git switch correct-branch         # 切到正确的分支
git stash pop                     # 恢复改动
git add .
git commit -m "feat: 改动内容"
```

## 5. 状态查看（git status）

```bash
git status                        # 完整状态：哪些改了、哪些已暂存、哪些未跟踪
git status -s                     # 精简模式（short），两列字母标记
git status -sb                    # 精简 + 显示当前分支名

# ── 精简模式标记含义 ──
#  M  file.py    → 已修改，未暂存（M 在右列）
# M   file.py    → 已修改，已暂存（M 在左列）
# MM  file.py    → 暂存后又改了（左列暂存状态，右列工作区状态）
# A   file.py    → 新增文件，已暂存
# ??  file.py    → 未跟踪（新文件，还没 git add）
# D   file.py    → 已删除
# R   old → new  → 重命名
```

### 实战：提交前用 status 做最终检查

```bash
git add src/main.py src/utils.py
git status                        # 检查暂存区
# 输出示例：
# On branch main
# Changes to be committed:     ← 绿色，将被提交
#   modified:   src/main.py
#   modified:   src/utils.py
# Changes not staged:           ← 红色，不会被提交
#   modified:   src/config.py
# Untracked files:              ← 灰色，新文件未跟踪
#   src/new_file.py

# 确认绿色区域是想提交的，红色是故意不提交的，再 commit
git commit -m "feat: 新增用户注册功能"
```

## 6. 查看历史（git log）

```bash
# ── 基本用法 ──
git log                           # 完整日志（hash + 作者 + 日期 + 信息）
git log --oneline                 # 每条一行（短 hash + 提交信息）
git log --oneline -10             # 只看最近 10 条
git log --oneline --graph --all   # 带分支图的全部历史（最直观）

# ── 过滤 ──
git log --author="wj"             # 只看某人的提交
git log --since="2024-01-01"      # 某日期之后
git log --until="2024-06-30"      # 某日期之前
git log --grep="fix"              # 提交信息包含 "fix" 的
git log -- src/main.py            # 只看某个文件的历史
git log -S "函数名"               # 搜索改动中包含指定字符串的提交（pickaxe）

# ── 格式化 ──
git log --pretty=format:"%h %ad %s" --date=short   # 自定义格式：短hash 日期 信息
# 常用占位符：%H(完整hash) %h(短hash) %an(作者) %ad(日期) %s(信息)

# ── 查看单条提交的详细改动 ──
git show <commit-hash>            # 显示某次提交的完整 diff
git show HEAD                     # 最新提交的改动
git show HEAD~2                   # 倒数第三次提交（HEAD~0=HEAD, ~1=上一条, ~2=上两条）
```

### 实战：看完日志后对比某次提交

```bash
git log --oneline -10             # 找到目标提交的 hash
git show abc1234                  # 看那次提交改了什么
git diff abc1234 HEAD             # 对比那次提交和当前的差异
```

## 7. 差异比较（git diff）

```bash
# ── 三区对比 ──
git diff                          # 工作区 vs 暂存区（还没 add 的改动）
git diff --staged                 # 暂存区 vs 最新提交（已 add、将被 commit 的改动）
git diff HEAD                     # 工作区 vs 最新提交（所有未提交的改动）

# ── 提交间对比 ──
git diff <commit1> <commit2>      # 两个提交之间的差异
git diff HEAD~3 HEAD              # 最近 3 次提交的累计改动
git diff main..feat/xxx           # 两个分支的差异

# ── 限定文件 ──
git diff -- src/main.py           # 只看某个文件的差异
git diff --stat                   # 只显示统计（哪些文件改了多少行）
git diff --name-only              # 只列出改动的文件名
git diff --name-status            # 文件名 + 改动类型（A/M/D）

# ── 忽略空白 ──
git diff -w                       # 忽略所有空白差异
git diff --ignore-blank-lines     # 忽略空行差异
```

### 实战：提交前确认改了什么

```bash
# 还没 add —— 看工作区改了什么
git diff                          # 详细改动
git diff --stat                   # 只看文件名和行数统计

# 已经 add —— 确认暂存区内容
git diff --staged                 # 即将 commit 的内容
git diff --staged --stat          # 统计视图

# 合并前 —— 看两个分支差了什么
git diff main..feat/login --stat  # 功能分支相比 main 改了哪些文件
```

## 8. .gitignore — 忽略文件

`.gitignore` 告诉 Git 哪些文件不要跟踪（不会出现在 `git status` 里）。

```gitignore
# ── Python 项目常见 ──
__pycache__/          # Python 字节码缓存目录
*.pyc                 # 编译后的字节码文件
*.pyo                 # 优化字节码
.venv/                # 虚拟环境
*.egg-info/           # 包构建产物
dist/                 # 打包输出
build/                # 构建临时目录

# ── IDE ──
.idea/                # PyCharm / IntelliJ
.vscode/              # VSCode（有些团队不忽略，看约定）
*.swp                 # Vim 交换文件

# ── 敏感文件 ──
.env                  # 环境变量（含密钥）
*.pem                 # 证书私钥
credentials.json      # 凭证

# ── 数据/日志 ──
data/                 # 本地数据目录
*.log                 # 日志文件
*.csv                 # 数据文件（看需求）

# ── 模式语法 ──
# *        匹配任意多个字符（不含 /）
# **       匹配任意层目录
# ?        匹配单个字符
# [abc]    匹配 a/b/c 中任一个
# !file    取反：前面忽略了，这行又加回来
# dir/     只匹配目录（不匹配同名文件）
```

```bash
# ── 已跟踪的文件后来想忽略 ──
# .gitignore 只对未跟踪的文件生效
# 已经 git add 过的文件，要先从跟踪中移除：
git rm --cached <file>            # 从 Git 跟踪中移除，但保留磁盘上的文件
git rm --cached -r <dir>/         # 递归移除整个目录的跟踪

# ── 全局忽略（所有仓库生效）──
git config --global core.excludesFile ~/.gitignore_global
# 然后在 ~/.gitignore_global 里写规则
```

### 实战：不小心把 .env 提交了，怎么从 Git 中移除

```bash
# 1. 加到 .gitignore
echo ".env" >> .gitignore

# 2. 从 Git 跟踪中移除（文件本身不删）
git rm --cached .env

# 3. 提交
git add .gitignore
git commit -m "chore: 移除 .env 跟踪，加入 gitignore"

# 之后 .env 还在磁盘上，但 git status 不再显示它
```
