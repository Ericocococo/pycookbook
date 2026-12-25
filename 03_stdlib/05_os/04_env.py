"""os —— 环境变量

标准库,无需安装,Python 3.12。运行: python 04_env.py

os.environ 是一个类 Mapping 对象:对它的修改立即生效于本进程,
子进程(subprocess)启动时继承修改后的快照。

学习阶段：
  ①–③ 读取 / 写入删除 / expandvars → env_vars.py
  ④–⑤ 常用变量 / 子进程继承 → env_subprocess.py
"""
import env_vars
import env_subprocess
from pathlib import Path

WORK = Path(__file__).parent / "data"


def setup():
    """准备工作目录(本脚本无临时文件产出,仅保持目录约定)"""
    WORK.mkdir(exist_ok=True)


if __name__ == "__main__":
    setup()
    env_vars.main()
    print()
    env_subprocess.main()
