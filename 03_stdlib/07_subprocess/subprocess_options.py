"""subprocess.run 选项 —— cwd / env / timeout

标准库。Python 3.12。
运行: python subprocess_options.py
（由 01_run.py 按顺序调用；也可单独运行）

演示：
  ⑤ cwd / env：指定工作目录和环境变量
  ⑥ timeout：设置超时，超时抛 TimeoutExpired
"""
import os
import subprocess


def demo05_cwd_env():
    """⑤ cwd / env：工作目录和环境变量

    术语：
      cwd   current working directory，子进程的起始工作目录
      env   子进程继承的完整环境变量 dict；传 None 则继承父进程的
    """
    print("⑤ cwd / env")

    # cwd：子进程在指定目录里执行
    r = subprocess.run(["python", "-c", "import os; print(os.getcwd())"],
                       capture_output=True, text=True,
                       cwd="C:/Windows")
    print("  cwd=C:/Windows 时 getcwd():", r.stdout.strip())

    # env：向子进程传递自定义环境变量
    custom_env = os.environ.copy()      # 先拷贝当前环境（否则 PATH 等也会丢失）
    custom_env["MY_VAR"] = "hello_sub"
    r = subprocess.run(
        ["python", "-c", "import os; print(os.getenv('MY_VAR'))"],
        capture_output=True, text=True,
        env=custom_env,
    )
    print("  子进程读到 MY_VAR:", r.stdout.strip())


def demo06_timeout():
    """⑥ timeout：超时保护

    术语：
      TimeoutExpired  超时后抛出的异常；进程并不会自动被杀死，需手动 kill
    """
    print("⑥ timeout")

    try:
        # 让子进程睡 10 秒，但我们只等 1 秒
        subprocess.run(
            ["python", "-c", "import time; time.sleep(10)"],
            timeout=1,
            capture_output=True,
        )
    except subprocess.TimeoutExpired as e:
        print("  超时！等了:", e.timeout, "秒")
        print("  命令:", e.cmd)


def main():
    """按顺序运行本阶段全部 demo。"""
    demo05_cwd_env()
    print()
    demo06_timeout()


if __name__ == "__main__":
    main()
