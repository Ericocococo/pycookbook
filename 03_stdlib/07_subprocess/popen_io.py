"""subprocess Popen 生命周期与 IO —— with / communicate / stdin

标准库。Python 3.12。
运行: python popen_io.py
（由 03_popen.py 按顺序调用；也可单独运行）

演示：
  ① with 语句管理 Popen 生命周期（自动 wait + 关闭管道）
  ② communicate()：一次性收发，内置防死锁
  ③ stdin 管道：向子进程发送数据
  ③-补 多行交互（simulate）
"""
import subprocess


def demo01_context_manager():
    """① with 语句管理 Popen

    术语：
      Popen   进程对象，代表一个正在运行的子进程
      __exit__ 时自动调用 wait()，等待子进程结束，并关闭 stdin/stdout/stderr 管道

    好习惯：始终用 with Popen(...) as proc，避免忘记 wait/close 导致僵尸进程。
    """
    print("① with Popen")

    with subprocess.Popen(
        ["python", "-c", "print('hello from popen')"],
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        output = proc.stdout.read()   # 子进程输出少时，read() 一次读完
        print("  读到:", repr(output.strip()))

    # 退出 with 块后，proc.returncode 已被填充
    print("  退出 with 后 returncode:", proc.returncode)


def demo02_communicate():
    """② communicate()：推荐方式，自动防止死锁

    术语：
      死锁   父进程等子进程写完 stdout，子进程等父进程读 stderr（或反之），
             双方阻塞，程序卡死。
      communicate()  在内部用线程同时读 stdout 和 stderr，避免死锁。
                     适合输出量"有限"的情况（全部读入内存）。

    返回：(stdout, stderr) 元组（text=True 时是 str，否则是 bytes）
    """
    print("\n② communicate()")

    proc = subprocess.Popen(
        ["python", "-c",
         "import sys; print('标准输出'); print('标准错误', file=sys.stderr)"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    stdout, stderr = proc.communicate()   # 等待结束，同时读完两条管道
    print("  stdout:", repr(stdout.strip()))
    print("  stderr:", repr(stderr.strip()))
    print("  returncode:", proc.returncode)


def demo03_stdin():
    """③ stdin 管道：向子进程发送数据

    communicate(input=...) 是发送 stdin 的最安全方式：
      - 发送完后自动关闭 stdin（子进程收到 EOF，不会阻塞等更多数据）
      - 同时读 stdout/stderr（防死锁）

    input= 接受 str（text=True 时）或 bytes。
    """
    print("\n③ stdin 输入")

    proc = subprocess.Popen(
        ["python", "-c",
         "import sys\n"
         "data = sys.stdin.read().strip()\n"
         "print(f'子进程收到: {data!r}')"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    stdout, _ = proc.communicate(input="你好，子进程\n")
    print("  子进程回复:", stdout.strip())


def demo04_stdin_interactive():
    """③-补 多行交互（simulate）

    用 communicate 一次性发多行，而不是反复调用 proc.stdin.write()。
    反复调用 write() 很容易导致死锁（子进程在等你发完，你在等子进程回复）。
    """
    print("\n③-补 多行 stdin 发送")

    script = (
        "import sys\n"
        "for line in sys.stdin:\n"
        "    print('  →', line.strip())\n"
    )
    proc = subprocess.Popen(
        ["python", "-c", script],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    # 一次性发送所有输入
    stdin_data = "第一行\n第二行\n第三行\n"
    stdout, _ = proc.communicate(input=stdin_data)
    print(stdout, end="")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_context_manager()
    demo02_communicate()
    demo03_stdin()
    demo04_stdin_interactive()


if __name__ == "__main__":
    main()
