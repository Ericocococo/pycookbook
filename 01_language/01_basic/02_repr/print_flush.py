"""对象表示 —— print 参数 flush 与实际场景

Python 3.12。
运行: python print_flush.py

演示：
  ④ flush：立即刷新缓冲区
  ⑤ 实际场景：进度条 / 打印到文件 / 打印到 stderr
"""
import sys


def demo04_flush():
    """④ flush：立即刷新输出缓冲区

    Python 的输出默认有缓冲，不是写一个字符就立刻显示一个字符。
    flush=True 强制立即将缓冲区内容发送到终端/文件。

    需要 flush 的场景：
      - 进度条（实时看到更新）
      - 子进程输出（父进程实时读取）
      - 程序可能崩溃时保证日志不丢失
    """
    print("\n④ flush 参数")

    import time

    # 不 flush：可能在缓冲区积累，不实时显示
    # flush=True：每次立即显示
    print("  进度: ", end="", flush=True)
    for i in range(5):
        print(f"{i+1}/5 ", end="", flush=True)   # 实时显示
        time.sleep(0.1)
    print()    # 换行


def demo05_practical():
    """⑤ 实际场景综合示例"""
    print("\n⑤ 实际场景")

    import time

    # 场景一：进度条
    total = 10
    print("  进度条: ", end="", flush=True)
    for i in range(total + 1):
        bar = "█" * i + "░" * (total - i)
        percent = i * 10
        print(f"\r  进度条: [{bar}] {percent:3d}%", end="", flush=True)
        time.sleep(0.05)
    print()    # 完成后换行

    # 场景二：表格输出
    print("\n  表格输出:")
    headers = ["姓名", "年龄", "城市"]
    rows = [("Alice", 30, "北京"), ("Bob", 25, "上海"), ("Charlie", 35, "广州")]

    print("  ", *headers, sep="\t")
    print("  " + "-" * 30)
    for row in rows:
        print("  ", *row, sep="\t")

    # 场景三：调试时区分正常输出和错误输出
    def process(data):
        if not data:
            print("  警告: 数据为空", file=sys.stderr)
            return
        print(f"  处理数据: {data}")

    process([1, 2, 3])
    process([])


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_flush()
    demo05_practical()


if __name__ == "__main__":
    main()
