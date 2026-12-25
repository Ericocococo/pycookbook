"""subprocess shell 管道对比 —— shell=True vs Python 原生管道

标准库。Python 3.12。
运行: python pipe_shell.py
（由 04_pipe.py 按顺序调用；也可单独运行）

演示：
  ④ shell=True 管道对比（简单但有风险）
"""
import subprocess


def demo04_shell_pipe_vs_python():
    """④ shell=True 管道 vs Python 原生管道

    shell=True 简便，但：
      1. 有命令注入风险（见 05_advanced.py）
      2. 跨平台差异大（Windows cmd 和 bash 语法不同）
      3. 只能拿到最后一条命令的 returncode（中间失败不易察觉）
      4. 调试困难（命令是一整个字符串）

    Python 原生管道：
      ✓ 安全（不经过 shell 解析）
      ✓ 可移植（纯 Python API）
      ✓ 每个进程的 returncode 都可以单独检查
    """
    print("\n④ shell=True 管道 vs Python 原生")

    # shell=True：简单但有局限
    r = subprocess.run(
        # Windows 用 & 分隔；Unix 用 ; 或 |
        'python -c "for i in range(5): print(i)" | '
        'python -c "import sys; print(sum(int(l) for l in sys.stdin))"',
        shell=True,
        capture_output=True,
        text=True,
    )
    print("  shell=True 结果:", r.stdout.strip())
    print("  只有最后进程的 returncode:", r.returncode)

    # Python 原生：稍繁琐但更可控
    p1 = subprocess.Popen(
        ["python", "-c", "for i in range(5): print(i)"],
        stdout=subprocess.PIPE, text=True,
    )
    p2 = subprocess.Popen(
        ["python", "-c",
         "import sys; print(sum(int(l) for l in sys.stdin))"],
        stdin=p1.stdout,
        stdout=subprocess.PIPE, text=True,
    )
    p1.stdout.close()
    out, _ = p2.communicate()
    p1.wait()
    print(f"  Python 原生结果: {out.strip()}，p1 returncode={p1.returncode}，p2 returncode={p2.returncode}")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_shell_pipe_vs_python()


if __name__ == "__main__":
    main()
