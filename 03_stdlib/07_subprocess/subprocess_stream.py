"""subprocess 编码与实时流 —— encoding / errors / 逐行读取

标准库。Python 3.12。
运行: python subprocess_stream.py
（由 02_output.py 按顺序调用；也可单独运行）

演示：
  ③ encoding / errors：精确控制字节解码
  ④ 实时逐行读取：Popen + stdout 迭代
"""
import subprocess


def demo03_encoding():
    """③ encoding / errors：精确控制字节解码

    术语：
      text=True       让 stdout/stderr 自动解码，等价于 encoding=locale 默认编码
      encoding        手动指定解码编码，如 "utf-8" "gbk" "cp936"
      errors          解码失败时的处理策略：
                        "strict"（默认）→ 抛 UnicodeDecodeError
                        "replace"       → 用 '?' 替换无法解码的字节
                        "ignore"        → 丢弃无法解码的字节

    Windows 中文系统默认编码是 cp936（GBK），遇到 UTF-8 输出需显式指定。
    """
    print("\n③ encoding / errors")

    # 显式指定 encoding（等价于 text=True，但更明确）
    r = subprocess.run(
        ["python", "-c", "print('你好，世界')"],
        stdout=subprocess.PIPE,
        encoding="utf-8",
    )
    print("  encoding=utf-8:", repr(r.stdout.strip()))

    # errors="replace"：遇到无法解码的字节，用 '?' 替换（不崩溃）
    r = subprocess.run(
        ["python", "-c",
         # 故意写入无效 UTF-8 字节（\xff\xfe）
         r"import sys; sys.stdout.buffer.write(b'hello\xff\xfe')"],
        stdout=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",   # 坏字节替换为 '?' 而非抛异常
    )
    print("  errors=replace:", repr(r.stdout))   # 'hello��' 或 'hello??'


def demo04_realtime():
    """④ 实时逐行读取（Popen + stdout 迭代）

    run() 必须等子进程全部结束才返回，无法实时看到输出。
    需要实时读取时，用 Popen + 逐行迭代 stdout。

    关键：
      python -u  子进程以无缓冲模式运行（否则输出会在缓冲区积攒，不实时）
      flush=True 每行 print 后立即刷新（也可以用 -u 统一解决）
    """
    print("\n④ 实时逐行读取")

    # 模拟一个持续输出的子进程（每 0.2 秒输出一行）
    script = (
        "import time, sys\n"
        "for i in range(4):\n"
        "    print(f'行 {i}', flush=True)\n"
        "    time.sleep(0.2)\n"
    )

    with subprocess.Popen(
        ["python", "-u", "-c", script],   # -u：无缓冲，保证实时
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        # 逐行读，不等子进程结束
        for line in proc.stdout:
            print("  实时收到:", line, end="")
    print("  子进程结束，returncode:", proc.returncode)


def main():
    """按顺序运行本阶段全部 demo。"""
    demo03_encoding()
    demo04_realtime()


if __name__ == "__main__":
    main()
