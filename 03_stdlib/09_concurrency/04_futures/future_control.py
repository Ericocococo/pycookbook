"""concurrent.futures —— Future 控制：取消与重试

标准库。Python 3.12。
运行: python future_control.py（也可由 03_as_completed.py 顺序调用）

复用 as_completed_basics.py 中的模拟请求函数 fetch / fetch_with_error。

演示：
  ④ 取消 Future
  ⑤ 综合场景：带重试的并发任务
"""
import concurrent.futures
import time
import random

from as_completed_basics import fetch, fetch_with_error


def demo04_cancel():
    """④ 取消 Future

    future.cancel() 只能取消还未开始的任务（在队列里等待的）。
    已经开始执行的任务无法取消。
    """
    print("\n④ 取消 Future")

    # 提交 10 个任务，线程池只有 2 个线程，后面的任务在排队
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futures = [ex.submit(fetch, f"url_{i}", 0.2) for i in range(8)]

        # 尝试取消后面的任务
        cancelled = 0
        for f in futures[2:]:    # 前 2 个已在执行，后面的在排队
            if f.cancel():
                cancelled += 1

        print(f"  成功取消 {cancelled} 个任务（未开始的才能取消）")
        done = [f for f in futures if f.done() and not f.cancelled()]
        print(f"  完成执行的: {len(done)} 个")


def demo05_retry():
    """⑤ 综合场景：带重试的并发任务"""
    print("\n⑤ 带重试的并发任务")

    MAX_RETRY = 2

    def fetch_with_retry(url):
        for attempt in range(MAX_RETRY + 1):
            try:
                delay = random.uniform(0.1, 0.3)
                fail = random.random() < 0.4   # 40% 失败概率
                return fetch_with_error(url, delay, fail)
            except ConnectionError as e:
                if attempt == MAX_RETRY:
                    return f"{url} 最终失败: {e}"
                time.sleep(0.05)   # 重试前等待

    urls = [f"api_{i}" for i in range(8)]

    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        results = list(ex.map(fetch_with_retry, urls))

    for r in results:
        print(f"  {r}")


def main():
    """顺序运行本阶段全部 demo"""
    demo04_cancel()
    demo05_retry()


if __name__ == "__main__":
    main()
