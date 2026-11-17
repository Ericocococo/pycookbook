# Git 进阶操作 — tag / cherry-pick / bisect / submodule / worktree / blame

## 1. 标签（git tag）

标签是指向特定提交的**不可移动**指针（和分支不同，分支会随提交前进）。用于标记版本号。

```bash
# ── 创建标签 ──
git tag v1.0                      # 轻量标签：只是一个名字指向当前提交
git tag -a v1.0 -m "正式版 1.0"  # 附注标签（推荐）：包含标签信息、作者、日期
git tag -a v1.0 abc1234           # 给历史某次提交打标签

# ── 查看标签 ──
git tag                           # 列出所有标签
git tag -l "v1.*"                 # 按模式过滤
git show v1.0                     # 查看标签详情和对应的提交

# ── 推送标签到远程 ──
git push origin v1.0              # 推送单个标签
git push origin --tags            # 推送所有本地标签

# ── 删除标签 ──
git tag -d v1.0                   # 删除本地标签
git push origin --delete v1.0     # 删除远程标签

# ── 切换到标签 ──
git checkout v1.0                 # 进入"分离 HEAD"状态（detached HEAD）
                                  # 只读查看，不要在这上面提交
git switch -c hotfix/v1.0 v1.0    # 基于标签创建新分支（如果需要修改）
```

### 版本号约定（Semantic Versioning）

```
v主版本.次版本.修订号
v1.2.3

主版本（major）：不兼容的 API 变更
次版本（minor）：向后兼容的新功能
修订号（patch）：向后兼容的 bug 修复
```

## 2. 拣选（git cherry-pick）

从另一条分支上选取**单个**提交，应用到当前分支（创建一个新提交，内容相同但 hash 不同）。

```bash
git cherry-pick <commit>          # 把指定提交应用到当前分支
git cherry-pick abc1234 def5678   # 连续拣选多个（按顺序应用）
git cherry-pick abc1234..def5678  # 拣选范围（不含 abc1234，含 def5678）

# ── 冲突处理 ──
# 冲突时和 merge 一样：手动解决 → git add → git cherry-pick --continue
git cherry-pick --abort           # 放弃拣选
git cherry-pick --skip            # 跳过当前这个提交，继续下一个

# ── 只应用改动，不自动提交 ──
git cherry-pick -n <commit>       # --no-commit，改动放到暂存区，你自己决定何时提交
```

**使用场景**：某个 bug 修复提交在 develop 上，需要紧急应用到 main；或从废弃分支挑几个有用的提交。

## 3. 二分查找（git bisect）

用二分法在提交历史中定位引入 bug 的那个提交。手动需要检查 N 个提交，bisect 只需要 log₂(N) 次。

```bash
# ── 基本流程 ──
git bisect start                  # 开始二分
git bisect bad                    # 标记当前提交为"有 bug"
git bisect good v1.0              # 标记 v1.0 为"没 bug"
# Git 自动 checkout 到中间的提交 → 你测试 → 告诉 Git 结果：
git bisect good                   # 这个没 bug
git bisect bad                    # 这个有 bug
# 重复几轮后 Git 输出：xxx is the first bad commit

git bisect reset                  # 结束，回到原来的分支

# ── 自动化 bisect（有测试脚本时）──
git bisect start HEAD v1.0
git bisect run python test_login.py
# Git 自动在每个检查点运行脚本，返回 0=good，非 0=bad
# 全自动找到引入 bug 的提交
```

## 4. 子模块（git submodule）

在一个 Git 仓库里引用另一个 Git 仓库（固定在某个提交）。

```bash
# ── 添加子模块 ──
git submodule add <url> libs/foo  # 在 libs/foo 目录引入另一个仓库
git commit -m "feat: 添加 foo 子模块"

# ── 克隆含子模块的仓库 ──
git clone --recurse-submodules <url>    # 克隆时自动拉子模块
# 或者分步：
git clone <url>
git submodule init                # 初始化子模块配置
git submodule update              # 下载子模块代码

# ── 更新子模块到远程最新 ──
git submodule update --remote     # 拉取子模块远程的最新提交
git add libs/foo                  # 记录新的提交指针
git commit -m "chore: 更新 foo 子模块"

# ── 查看子模块状态 ──
git submodule status              # 显示子模块当前提交

# ── 删除子模块 ──
git submodule deinit libs/foo     # 取消注册
git rm libs/foo                   # 从工作区和索引中移除
# 手动删除 .git/modules/libs/foo 目录
```

### 子模块 vs monorepo

| 对比 | 子模块 | monorepo |
|------|--------|----------|
| 依赖管理 | 固定在某个 commit，手动更新 | 统一仓库，始终最新 |
| 复杂度 | 高（clone/pull 都需要额外操作） | 低（一个 clone 搞定） |
| 适合 | 引用外部/独立的仓库 | 紧密协作的多项目 |

> 实际项目中多仓库（主仓库 + 公共库子模块）的完整协作流程，见 [06_team_workflow.md](06_team_workflow.md)。

## 5. 工作树（git worktree）

一个仓库挂多个工作目录，每个目录可以在不同分支上工作，不需要 stash 来回切。

```bash
# ── 创建额外的工作树 ──
git worktree add ../hotfix-tree hotfix/bug
# 在 ../hotfix-tree 目录创建一个检出了 hotfix/bug 分支的工作区
# 主仓库和 worktree 共享同一个 .git，提交历史互通

# ── 创建新分支的工作树 ──
git worktree add -b fix/urgent ../urgent-fix main
# 从 main 创建新分支 fix/urgent，检出到 ../urgent-fix

# ── 查看所有工作树 ──
git worktree list

# ── 删除工作树 ──
git worktree remove ../hotfix-tree  # 删除工作树目录并清理引用
git worktree prune                  # 清理已手动删除的工作树引用
```

**使用场景**：正在开发功能，突然要修紧急 bug——不用 stash，直接在另一个目录切分支改。

## 6. 追溯（git blame / log）

```bash
# ── 逐行追溯：谁在什么时候改了这一行 ──
git blame <file>                  # 每行显示：commit hash + 作者 + 日期 + 行内容
git blame -L 10,20 <file>         # 只看第 10-20 行
git blame -L 10,+5 <file>         # 从第 10 行开始看 5 行

# ── 查看某个文件的完整变更历史 ──
git log --follow <file>           # --follow 能跟踪重命名前的历史
git log --follow -p <file>        # 带 diff，看每次改了什么

# ── 查看某行代码的历史（什么时候加的、被谁改过）──
git log -L 15,15:<file>           # 追踪第 15 行的所有变更历史
git log -L :函数名:<file>         # 追踪某个函数的变更历史（Git 能识别函数边界）
```

## 7. 其他实用命令

```bash
# ── 交互式暂存 ──
git add -p                        # 逐块（hunk）选择要暂存的改动
                                  # y=暂存 n=跳过 s=拆分更小的块 q=退出

# ── 查看某次提交改了哪些文件 ──
git diff-tree --no-commit-id --name-only -r <commit>

# ── 统计 ──
git shortlog -sn                  # 每个作者的提交数排行
git log --pretty=format: --name-only | sort | uniq -c | sort -rn  # 哪些文件改得最多

# ── 清理 ──
git gc                            # 垃圾回收 + 压缩（Git 会自动做，一般不需手动）
git gc --prune=now                # 立刻清理所有过期对象

# ── 导出 ──
git archive --format=zip HEAD -o project.zip   # 把当前提交导出为 zip（不含 .git）

# ── .gitattributes ——控制 Git 如何处理文件 ──
# 写在仓库根目录的 .gitattributes 文件里
*.py    text diff=python          # Python 文件用文本模式 + Python diff 语法
*.png   binary                    # 图片用二进制模式（不做行尾转换、不 diff）
*.csv   text eol=lf               # CSV 强制 LF 换行（跨平台一致）
```
