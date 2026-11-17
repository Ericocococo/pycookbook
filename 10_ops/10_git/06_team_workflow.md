# Git 企业协作实战 — 三级分支 + Submodule 多仓库流程

整理自真实项目（codestrategy 框架 / quant.public 公共库 / frame 引擎）的日常 Git 流程。
前五个文件教单条命令，本文是完整的团队协作工作流——分支怎么流转、公共库怎么共享、指针怎么升级。

> 个人分支在本文统一写作 `dev_wj`（你的名字缩写），以实际仓库为准。
> 切换分支沿用真实项目的 `git checkout` 写法，与 [02_branch.md](02_branch.md) 推荐的 `git switch` 完全等价。

## 1. 分支模型与仓库结构

### 三级分支

| 分支 | 角色 | 谁可以操作 |
|------|------|-----------|
| `master` | 生产/发布分支，线上跑的就是它 | 通常只有负责人/CI 能推（保护分支） |
| `dev` | 集成/测试分支，功能先汇到这里测 | 从 `dev_wj` 合入 |
| `dev_wj` | 个人开发分支，你的地盘 | 只有你 |

流向单向：`dev_wj → dev → master`

### 仓库结构（submodule）

```
codestrategy/           # 主仓库（你的开发主战场）
├── quant.public/       # 子模块！不是普通目录，是独立仓库
│   └── (公共库代码)      # 被多个项目共享：codestrategy、frame…
└── (业务代码)

frame/                  # 另一个主仓库，也引用了 quant.public
└── quant.public/       # 同一个公共库的另一份引用
```

关键理解：**quant.public 是独立仓库**，它有自己的分支（自己的 dev）、自己的远程。
父仓库（codestrategy / frame）里记录的只是它"钉在哪个提交"（指针）。
改了公共库，要**两处提交**：

1. 公共库仓库里：commit + push（代码本身）
2. 父仓库里：`git add quant.public` + commit（把指针升级提交上去）

## 2. 基础命令

```bash
# ── 查看远端 ──
git remote                        # 列出远端名（一般就一个 origin）
git remote -v                     # 远端名 + URL（fetch/push 各一行）

# ── 更新远端代码（只有一个远端时，三条等价）──
git fetch                         # 用当前分支的跟踪配置推断远端
git fetch origin                  # 显式指定远端
git fetch --all                   # 拉取所有远端（多远端时才有区别）

# ── 查看当前分支 ──
git branch                        # 分支列表，* 标记当前分支
git branch --show-current         # 只输出当前分支名（干净，方便复制）
```

## 3. 日常开发循环（dev_wj 上干活）

### ① 开工：更新自己

```bash
git pull origin dev_wj            # 拉取自己分支的远程更新（昨天 push 的备份）
# 前提：当年 push 时用过 -u 设跟踪，才能简写成 git pull
```

### ② 开发：写代码、提交、推送

```bash
# ...写代码...
git status                        # 看改了哪些文件
git add xx                        # 加入暂存区（按需指定文件，慎用 git add .）
git commit -m "feat: xxx"         # 提交
git push origin dev_wj            # 先推上去 = 备份 + 让同事可见
```

**为什么先 push**：push 后你的进度在服务器上有备份，电脑坏了不丢；同事也能看到你在干什么。

### ③ 吸收 dev 最新（关键步骤）

别人往 dev 合了新代码，你要吸收进自己的分支，避免越拖冲突越大：

```bash
git fetch origin                  # 下载远程所有更新（刷新各分支的 origin/xxx 引用）
git fetch origin dev:dev          # 免切分支，把本地 dev 快进到 origin/dev（同时刷新 origin/dev）
git merge dev                     # 把 dev 合并进当前的 dev_wj
# 如果有冲突：解决 → git add <冲突文件> → git commit
git push origin dev_wj            # 吸收完成，推上去
```

`git fetch origin dev:dev` 拆解：

```
git fetch <远程> <远程分支>:<本地分支>
#         origin    dev      dev
# 把 origin 的 dev 下载下来，直接更新本地 dev —— 人不用切走
```

等价于 `git checkout dev && git pull origin dev && git checkout dev_wj`，但少了来回切分支。

| 写法 | 效果 |
|------|------|
| `git fetch origin` | 只更新情报（`origin/dev` 引用），**不动本地 dev** |
| `git fetch origin dev:dev` | 更新情报 + **把本地 dev 快进到远程最新** |

两个前提（不满足会报错，这是它的保护机制）：

1. **本地 dev 必须能快进**（本地 dev 没有远程没有的提交）——一般满足，因为规矩就是 dev 上不直接开发。如果有本地提交会报 `(non-fast-forward)` 拒绝。
2. **你人不能正站在 dev 分支上**——Git 拒绝 fetch 更新当前检出分支。真正原因是 fetch 不碰工作区和索引，如果悄悄挪走当前分支的 ref，会造成"分支 ref 与工作区不一致"。站 dev 上时会报 `fatal: refusing to fetch into branch ...`（即使 dev 已是最新也拒绝）。这正是"免切分支"的前提：人留在 dev_wj。

> 附：本地还没有 dev 分支时，这条命令会**自动创建**它（指向 origin/dev 最新），但不会设置跟踪关系——之后在 dev 上拉取要写全 `git pull origin dev`。

### ④ 循环

每天重复 ②③：写一点 → 提交 → 推 → 吸收 dev → 继续。

## 4. 合并到 dev / master

功能开发完、测试通过后，向上合并：

```bash
# ── 合并到 dev ──
git checkout dev
git pull origin dev               # 先更新本地 dev（防止落后导致 push 被拒）
git merge dev_wj                  # 把个人分支合并进来
git push origin dev

# ── 合并到 master（有权限时才本地合，否则走 MR）──
git checkout master
git pull origin master            # 同上，先拉
git merge dev
git push origin master

# ── 回到个人分支继续干活 ──
git checkout dev_wj
```

**两个注意**：

- `git pull` 是必须的：你 `fetch dev:dev` 可能是几小时前的事，中间只要有同事推过 dev，merge 完 push 就会被拒（提示 `fetch first` 或 `non-fast-forward`，按提示先 pull 再推）。
- master 一般有保护规则（branch protection），普通开发者 push 会被服务器拒绝。被拒就走 MR（网页发起 + review + 合并），公司明确允许就直接推。

## 5. 公共库协作（submodule 双仓库流程）

### 5.1 场景一：在公共库里改代码

```bash
cd quant.public                   # 进入子模块目录
git branch --show-current         # 核实当前分支 = dev（公共库自己的 dev）
git status                        # 看改动
git add xx
git commit -m "feat: xxx"
git pull origin dev               # 先拉：防止别人刚好在你提交期间推过
git push origin dev               # 再推（push 被拒时按提示 pull 后再推）
git status                        # 确认与 origin/dev 同步（"up to date"），即推送成功
```

注意最后一步别用 `git log --oneline -3` 确认——它显示的是本地提交历史，push 成没成功都会显示，确认不了推送结果。

注意：这里的 dev 是**公共库仓库自己的 dev 分支**，和主仓库的 dev 是两回事。

### 5.2 场景二：父仓库升级指针

公共库有新版了，父仓库把指针升上去：

```bash
cd ..                             # 回到主仓库根目录

# 方式 A：一条命令更新（前提：已配置追踪的分支 = dev）
git submodule update --remote quant.public
# 未配置 branch 时，它追的是子模块远程 HEAD（通常是 master/main），
# 而不是公共库的 dev——可能拿到 master 上还没发布的代码！
# 一次性配置（会改 .gitmodules，提交后对所有人生效）：
git submodule set-branch --branch dev quant.public
git add .gitmodules
git commit -m "chore: 配置公共库子模块跟踪 dev 分支"

# 方式 B：手动进公共库拉（明确拿 dev 最新，不依赖配置）
cd quant.public
git checkout dev                  # 若处于游离状态，先切回 dev 分支
git pull
cd ..

# 查看状态：+ 号表示子模块实际提交 ≠ 父仓库记录的指针
git submodule status

# 提交新指针
git add quant.public              # 父仓库里记录新的提交指针
git commit -m "chore: 公共库指针升级(xxx)"
git push origin dev_wj            # 推到自己的开发分支
```

方式 A 和方式 B 的效果差异（实测确认）：

| | 方式 A（update --remote） | 方式 B（cd 进去 pull） |
|---|---|---|
| 追哪个分支 | 配置的 branch；**没配置时追远程 HEAD（通常 master/main）** | 明确是你 checkout 的 dev |
| 完成后子模块状态 | 游离 HEAD（detached） | 留在 dev 分支上 |
| 建议 | 先做 `set-branch` 配置再用 | 最稳，不依赖配置 |

### 5.3 `git submodule status` 符号含义

| 前缀 | 含义 | 你要做什么 |
|------|------|-----------|
| 无 | 子模块当前提交 = 父仓库记录的指针（一致） | 没事 |
| `+` | 不一致（两个方向都可能，见下） | 判断方向后处理 |
| `-` | 子模块还没初始化（没 clone 下来） | `git submodule update --init` |
| `U` | 子模块有合并冲突（父仓库里的 gitlink 冲突） | 进子模块 merge 或切到合适的提交，回父仓库 `git add quant.public` + `commit` |

`+` 的两个方向——**光看符号分不出来**，要对比两边的提交才知道谁新：

```bash
git ls-files -s quant.public      # 父仓库"记录"的指针 sha（在父仓库里执行）
git -C quant.public log --oneline -3   # 子模块工作区当前在哪个提交
```

```
方向一：你在子模块里 pull/update 拿了新代码
       → 工作区比父仓库记录的新 → 该提交指针了（升级场景）
方向二：父仓库 pull 后记录的指针变了，但子模块还没 update
       → 工作区比记录的旧 → 需要 git submodule update 跟上
```

### 5.4 `update` vs `update --remote`

```bash
git submodule update              # 切到父仓库记录的指针（"对齐记录"，不一定最新）
git submodule update --remote quant.public   # 追配置的分支最新（"升级到最新"）
#   追哪个分支 = submodule.<name>.branch 配置（见 5.2）；
#   没配置时追子模块远程 HEAD（通常 master/main），不是公共库 dev！
```

- 别人 pull 了你的指针升级后，跑 `git submodule update` 就对齐到你记录的版本 ✓
- 自己要拿公共库最新代码时，用 `--remote`（前提：branch 已配置）或 cd 进去 pull ✓

### 5.5 detached HEAD 注意

`git submodule update`（含 `--remote`）之后，子模块处于**游离 HEAD（detached HEAD）**状态——HEAD 直接指向某个提交，不在任何分支上。只读/编译没问题；**要在子模块里改代码提交，必须先切回分支**：

```bash
cd quant.public
git checkout dev                  # 从游离状态切回 dev 分支
git pull                          # 本地 dev 可能还停在切走前的旧提交，拉一次才是最新
# 切回分支后才能正常 commit / push
```

（方式 B 的流程之所以是 checkout → pull 两步，就是这个原因。）

## 6. 完整流程一页速查

| 场景 | 命令 |
|------|------|
| 开工更新自己 | `git pull origin dev_wj` |
| 开发提交 | `git add xx` → `git commit -m "feat: xxx"` → `git push origin dev_wj` |
| 吸收 dev 最新 | `git fetch origin` → `git fetch origin dev:dev` → `git merge dev` → `git push origin dev_wj` |
| 合并到 dev | `git checkout dev` → `git pull origin dev` → `git merge dev_wj` → `git push origin dev` |
| 合并到 master | `git checkout master` → `git pull origin master` → `git merge dev` → `git push origin master` |
| 回个人分支 | `git checkout dev_wj` |
| 改公共库 | `cd quant.public` → 确认在 dev → `add`/`commit` → `pull origin dev` → `push origin dev` |
| 升级公共库指针 | （先 `set-branch` 配好）`git submodule update --remote quant.public` → `git add quant.public` → `commit` → `push` |
| 对齐别人的指针 | `git submodule update` |
| 查子模块状态 | `git submodule status`（`+` = 不一致） |

## 7. 坑清单

| 坑 | 后果 | 正确做法 |
|----|------|----------|
| 合并到 dev 前忘记 `git pull` | push 被拒（提示 `fetch first` / `non-fast-forward`） | checkout 后先 pull 再 merge |
| 站 / 停在 dev 分支上执行 `git fetch origin dev:dev` | 报错 refusing to fetch | 人留在 dev_wj 上执行（这正是该命令的用法） |
| 公共库改完只 push 了主仓库指针 | 别人拉下来找不到那个 commit，新版 git 在对方 `pull` 阶段就直接报错（Errors during submodule fetch） | 公共库和指针**两处都要 push** |
| `git commit` 后忘记推公共库 | 同上，指针指向不存在的提交 | 进公共库 `git push origin dev` |
| `update --remote` 未配 branch 就升级指针 | 可能拿到 master/main 最新，把未发布代码带进来 | 先 `git submodule set-branch --branch dev quant.public` |
| `update --remote` 后直接改代码提交 | 提交落在游离 HEAD 上，容易丢 | 先 `git checkout dev` 再改 |
| 换版本查指针对不对时只看 `git submodule status` | 两个方向的 `+` 长得一样，分不清该升级还是该对齐 | 对比 `git ls-files -s`（记录）与子模块 `git log`（实际） |
| 长期不吸收 dev | 合并时大量冲突 | 每天开工/开发中定期吸收 |
| 对 dev / master 强推 | 覆盖同事提交 | 永远不做；个人分支才可强推 |
| 下班不 push | 电脑坏了丢代码 | 每天 push 自己的分支 |
