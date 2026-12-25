"""subprocess Popen 状态控制 —— poll / wait

标准库。Python 3.12。
运行: python popen_state.py
（由 03_popen.py 按顺序调用；也可单独运行）

演示：
  ④ poll()：非阻塞检查进程是否结束
  ⑤ wait()：阻塞等待，以及为什么要配合 communicate 而非直接 wait+read
"""
import subprocess
import time


def demo05_poll():
    """④ poll()：非阻塞检查进程状态

    术语：
      poll()  立即返回，不阻塞：
                - 子进程仍在运行 → 返回 None
                - 子进程已结束   → 返回 returncode（整数）

    适合：父进程需要同时做别的事情，周期性检查子进程是否结束。
    """
    print("\n④ poll() 非阻塞轮询")

    proc = subprocess.Popen(
        ["python", "-c", "import time; time.sleep(0.5); print('done')"],
        stdout=subprocess.PIPE,
        text=True,
    )

    for i in range(10):
        code = proc.poll()
        if code is None:
            print(f"  轮询 {i}: 进程仍在运行...")
        else:
            print(f"  轮询 {i}: 进程结束，returncode={code}")
            break
        time.sleep(0.1)

    proc.wait()   # 保证完全回收，即使已经结束也无害


def demo06_wait_pitfall():
    """⑤ wait() 与"PIPE + wait"死锁陷阱

    wait() 阻塞直到子进程结束。
    但！如果子进程输出量大 + stdout=PIPE + 父进程 wait() 而不读管道：
      管道缓冲区被填满 → 子进程阻塞在 write → 父进程 wait 永远等不到结束 → 死锁

    正确做法：
      输出量少   → communicate()（内部自动读完）
      需要实时   → Popen + for line in proc.stdout 迭代
      只等结束   → 不用 PIPE（不捕获输出）时，wait() 才安全
    """
    print("\n⑤ wait() 安全用法")

    # 安全：不捕获输出（没有 PIPE），直接 wait
    proc = subprocess.Popen(
        ["python", "-c", "import time; time.sleep(0.2)"],
        # 没有 stdout=PIPE，不会死锁
    )
    try:
        code = proc.wait(timeout=2)   # 最多等 2 秒
        print("  进程结束，returncode:", code)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()   # kill 后也要 communicate 清理
        print("  超时，已强制终止")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo05_poll()
    demo06_wait_pitfall()


if __name__ == "__main__":
    main()
