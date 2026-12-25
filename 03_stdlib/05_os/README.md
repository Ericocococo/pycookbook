# os —— 操作系统接口(路径 / 目录 / 文件 / 环境变量 / 进程)

| 文件 | 内容 |
|------|------|
| `01_path.py` | 入口 · os.path 字符串路径函数:join / split / abspath / exists / getsize / commonpath 等 |
| `path_basics.py` | 阶段模块（可单独运行）· join / split / dirname / basename / splitext / splitdrive |
| `path_query.py` | 阶段模块（可单独运行）· 路径谓词 / 规范化与展开 / 文件属性 / 公共路径 |
| `02_dir_ops.py` | 目录操作:getcwd / listdir / scandir(DirEntry) / makedirs / walk(含剪枝) |
| `03_file_ops.py` | 入口 · 文件操作:remove / rename / replace / stat / access / chmod / link / symlink |
| `file_ops_basic.py` | 阶段模块（可单独运行）· remove / unlink / rename / replace / stat |
| `file_ops_permissions.py` | 阶段模块（可单独运行）· access / chmod / link / symlink |
| `04_env.py` | 入口 · 环境变量:os.environ 读写 / expandvars / 常用变量 / 子进程继承 |
| `env_vars.py` | 阶段模块（可单独运行）· 环境变量读取 / 写入删除 / expandvars |
| `env_subprocess.py` | 阶段模块（可单独运行）· 常用环境变量 / 子进程继承 |
| `05_process.py` | 进程与系统常量:name/sep/pathsep / pid / cpu_count / urandom / os.times |

## 运行

标准库，无需安装，Python 3.12。在本目录执行：

```bash
# 入口：按顺序运行全部 demo
python 01_path.py
python 02_dir_ops.py
python 03_file_ops.py
python 04_env.py
python 05_process.py

# 阶段模块：可单独运行，按学习顺序
python path_basics.py
python path_query.py
python file_ops_basic.py
python file_ops_permissions.py
python env_vars.py
python env_subprocess.py
```

01–03 会在脚本旁 `data/` 目录生成文件（已被 `.gitignore` 忽略，运行时清空重建）；阶段模块 `path_query.py`、`file_ops_basic.py`、`file_ops_permissions.py` 单独运行时也使用同一 `data/` 目录。03 与 `file_ops_permissions.py` 在 Windows 下创建符号链接需要管理员权限或开发者模式，脚本会自动跳过。

`01_path.py` 当前只启用 ①（其余阶段默认注释），可取消入口注释或单独运行 `path_query.py`。

### path_basics.py

运行：`python path_basics.py`

内容：os.path ① join / split / dirname / basename / splitext / splitdrive。

预期输出：跨平台拼接的 `home\user\projects\main.py`、`split` 拆出的目录与文件名、`splitext` 结果 `('main', '.py')` 与 `('archive.tar', '.gz')`；Windows 下 `splitdrive` 输出 `drive='C:'` 与剩余路径。

### path_query.py

运行：`python path_query.py`

内容：os.path ②–⑤ 路径谓词、规范化与展开、文件大小与时间戳、公共路径与相对路径。

预期输出：exists / isfile / isdir / isabs / islink 的布尔对照；abspath / realpath / expanduser / expandvars / normpath 的转换结果；`sample.txt` 大小 11 字节与三个时间戳；commonpath 公共目录及 `app\main.py`、`lib\helper.py` 相对路径。

### file_ops_basic.py

运行：`python file_ops_basic.py`

内容：os 文件操作 ①–③ remove / unlink、rename / replace、stat 字段含义。

预期输出：remove / unlink 后文件存在为 False，缺失文件安全跳过；rename 后原文件消失、renamed 存在，replace 覆盖 `final.txt` 内容；stat 输出 `st_size: 10`、权限位、inode、nlink 等字段。

### file_ops_permissions.py

运行：`python file_ops_permissions.py`

内容：os 文件操作 ④–⑥ access 权限检查、chmod 权限位、link / symlink / readlink。

预期输出：F_OK / R_OK / W_OK / X_OK 检查结果；chmod 只读后 W_OK 为 False，恢复可写后为 True；硬链接 inode 相同、nlink 为 2，符号链接 islink 为 True 并读回目标内容（Windows 无权限时显示跳过提示）。

### env_vars.py

运行：`python env_vars.py`

内容：os 环境变量 ①–③ os.environ 读取、写入 / 删除 / pop、os.path.expandvars 展开。

预期输出：变量总数与前 5 个键、PATH 前 60 字符、缺失变量默认值；MY_DEMO_VAR 写入 / 修改 / del 与 POP_ME 的 pop；`%GREET_DEMO%`、`$GREET_DEMO` 展开为 `Hello, world!`，未定义变量原样保留。

### env_subprocess.py

运行：`python env_subprocess.py`

内容：os 环境变量 ④–⑤ 常用环境变量列表与 subprocess 继承。

预期输出：PATH / HOME / TEMP / USERNAME 等变量值与截断显示；子进程继承读到 `from_parent_process`，自定义 env 快照读到 `overridden_in_child`，父进程变量保持不变。


## 适用

- 低级文件系统操作(stat / chmod / link)，不需要面向对象封装时
- 读写、传递环境变量（subprocess 继承）
- 获取进程信息（pid / ppid / cpu_count）和密码学随机数（urandom）
- 维护旧代码或需要纯字符串路径函数（os.path）

## 不适用

- 拼路径、创建目录树、递归遍历 → `pathlib`（面向对象，更现代，见 02_pathlib）
- 整目录复制 / 移动 / 归档 → `shutil`（见 03_shutil）
- 深度进程控制（管道 / 超时 / 返回码 / 并发）→ `subprocess`

## 核心速查

```python
import os, os.path

# 路径字符串（os.path）
os.path.join('a', 'b', 'c.txt')      # 'a\\b\\c.txt'（Windows）/ 'a/b/c.txt'（Unix）
os.path.abspath('rel')               # 当前目录 + 相对路径 → 绝对路径
os.path.dirname('/a/b.txt')          # '/a'
os.path.basename('/a/b.txt')         # 'b.txt'
os.path.splitext('b.txt')            # ('b', '.txt')
os.path.exists('/a/b.txt')           # True / False
os.path.getsize('/a/b.txt')          # 文件字节数

# 目录
os.getcwd()                          # 当前工作目录（绝对路径字符串）
os.makedirs('a/b/c', exist_ok=True)  # 递归建目录，exist_ok 防报错
list(os.scandir('.'))                # DirEntry 列表（比 listdir 快，有属性缓存）
for root, dirs, files in os.walk('.'): ...  # 递归遍历，dirs[:] 修改可剪枝

# 文件
os.remove('f.txt')                   # 删文件（不存在则 FileNotFoundError）
os.rename('old', 'new')              # 重命名 / 移动
os.replace('src', 'dst')             # 原子覆盖替换（3.3+）
os.stat('f.txt').st_size             # 文件大小（字节）
os.access('f.txt', os.W_OK)         # 检查读写执行权限

# 环境变量
os.environ.get('HOME', '')           # 读（不存在返回默认值）
os.environ['MY_VAR'] = 'val'        # 写（对子进程立即可见）
os.path.expandvars('%PATH%')         # Windows：展开 %VAR%；Unix：展开 $VAR

# 进程
os.getpid()                          # 当前进程 PID
os.cpu_count()                       # 逻辑 CPU 核心数
os.urandom(16)                       # 16 字节密码学安全随机数
```
