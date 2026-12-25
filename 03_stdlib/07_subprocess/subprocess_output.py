"""subprocess 输出目的地 —— PIPE / DEVNULL / stderr 策略

标准库。Python 3.12。
运行: python subprocess_output.py
（由 02_output.py 按顺序调用；也可单独运行）

演示：
  ① PIPE vs DEVNULL vs 默认（不捕获）
  ② stderr 三种策略：分别捕获 / 合并 / 静默
"""
import subprocess


def demo01_pipe_vs_devnull():
    """① 三种输出目的地对比"""
    print("① 三种输出模式")

    # 默认：子进程输出直接打到终端，父进程拿不到
    print("  [不捕获] 子进程输出直接出现在终端 ↓")
    subprocess.run(["python", "-c", "print('我在终端')"])

    print()

    # PIPE：父进程通过管道读取，终端看不到
    r = subprocess.run(
        ["python", "-c", "print('我在管道')"],
        stdout=subprocess.PIPE,
        text=True,
    )
    print("  [PIPE] 父进程捕获到:", repr(r.stdout.strip()))

    # DEVNULL：输出被丢弃，终端和父进程都看不到
    r = subprocess.run(
        ["python", "-c", "print('我被丢弃了')"],
        stdout=subprocess.DEVNULL,
    )
    print("  [DEVNULL] returncode:", r.returncode, "（输出已静默丢弃）")


def demo02_stderr():
    """② stderr 的三种处理策略

    子进程有两条输出流：
      stdout  正常输出（print 默认走这里）
      stderr  错误/诊断输出（print(file=sys.stderr)、traceback 走这里）

    三种策略：
      capture_output=True      分别捕获 stdout 和 stderr（最常用）
      stderr=STDOUT            合并到 stdout（适合需要完整日志的场景）
      stderr=DEVNULL           静默错误
    """
    print("\n② stderr 处理策略")

    # 策略一：分别捕获（stdout 和 stderr 互不干扰）
    r = subprocess.run(
        ["python", "-c",
         "import sys; print('out内容'); print('err内容', file=sys.stderr)"],
        capture_output=True,   # stdout=PIPE + stderr=PIPE 的缩写
        text=True,
    )
    print("  [分别捕获] stdout:", repr(r.stdout.strip()))
    print("  [分别捕获] stderr:", repr(r.stderr.strip()))

    # 策略二：合并到 stdout（stderr 内容按顺序混入 stdout）
    r = subprocess.run(
        ["python", "-c",
         "import sys; print('out'); print('err', file=sys.stderr)"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,   # stderr 流合并进 stdout
        text=True,
    )
    print("  [合并] 混合流:", repr(r.stdout.strip()))

    # 策略三：静默 stderr，只捕获 stdout
    r = subprocess.run(
        ["python", "-c",
         "import sys; sys.stderr.write('error'); print('ok')"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,  # 丢弃 stderr
        text=True,
    )
    print("  [DEVNULL stderr] 只拿 stdout:", repr(r.stdout.strip()))


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_pipe_vs_devnull()
    demo02_stderr()


if __name__ == "__main__":
    main()
