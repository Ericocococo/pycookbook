"""os 环境变量进阶 —— 常用变量与子进程继承

标准库，无需安装。Python 3.12。
运行: python env_subprocess.py
（由 04_env.py 按顺序调用；也可单独运行）

演示：
  ④ 常用环境变量：PATH / HOME / TEMP / USERNAME / PYTHONPATH 等
  ⑤ 子进程继承：修改 os.environ 对 subprocess 的影响
"""
import os
import subprocess
import sys


def demo04_common_vars():
    """④ 常用环境变量:PATH / HOME / TEMP / USERNAME / PYTHONPATH 等"""
    print("④ 常用环境变量:")

    # (变量名, 说明, 典型值截断长度)
    vars_info = [
        ("PATH",             "可执行文件搜索路径(多个目录用 pathsep 分隔)", 60),
        ("HOME",             "用户主目录(Linux/Mac)",                       80),
        ("USERPROFILE",      "用户主目录(Windows)",                          80),
        ("TEMP",             "临时文件目录(Windows)",                         80),
        ("TMPDIR",           "临时文件目录(Linux/Mac)",                       80),
        ("USERNAME",         "当前用户名(Windows)",                          40),
        ("USER",             "当前用户名(Linux/Mac)",                        40),
        ("PYTHONPATH",       "Python 模块搜索路径(可选,未设置则无此变量)",    60),
        ("PYTHONIOENCODING", "Python IO 编码(如 utf-8)",                     40),
        ("VIRTUAL_ENV",      "激活的虚拟环境路径(conda/venv 激活时存在)",     60),
    ]
    for var, desc, limit in vars_info:
        val = os.environ.get(var, "(未设置)")
        display = val[:limit] + ("..." if len(val) > limit else "")
        print(f"  {var:<22}: {display}")


def demo05_subprocess_inherit():
    """⑤ 子进程继承:修改 os.environ 对 subprocess 的影响"""
    print("⑤ 子进程继承 os.environ:")

    # 父进程写入变量
    os.environ["DEMO_PARENT_VAR"] = "from_parent_process"

    # 子进程自动继承父进程的 environ
    result = subprocess.run(
        [sys.executable, "-c",
         "import os; print(os.environ.get('DEMO_PARENT_VAR', 'NOT_FOUND'))"],
        capture_output=True, text=True,
    )
    print("  子进程继承读到:", result.stdout.strip())

    # 用 env 参数传递自定义快照(覆盖指定变量,不影响父进程)
    custom_env = os.environ.copy()
    custom_env["DEMO_PARENT_VAR"] = "overridden_in_child"
    result2 = subprocess.run(
        [sys.executable, "-c",
         "import os; print(os.environ.get('DEMO_PARENT_VAR', 'NOT_FOUND'))"],
        capture_output=True, text=True,
        env=custom_env,
    )
    print("  自定义 env 快照传递:", result2.stdout.strip())

    # 父进程的变量没有被子进程修改影响
    print("  父进程变量仍是:", os.environ["DEMO_PARENT_VAR"])

    del os.environ["DEMO_PARENT_VAR"]


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_common_vars()
    print()
    demo05_subprocess_inherit()


if __name__ == "__main__":
    main()
