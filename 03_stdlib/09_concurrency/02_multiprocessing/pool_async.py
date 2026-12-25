"""multiprocessing —— Pool 进阶：apply_async / imap / with Pool

标准库。Python 3.12。
运行: python pool_async.py（也可由 02_pool.py 顺序调用）

复用 pool_map.py 中的模块级任务函数（square / slow_square）。

演示：
  ③ apply_async：异步提交单个任务，不阻塞
  ④ imap / imap_unordered：惰性版 map，适合大数据
  ⑤ 进程池上下文管理器（with Pool）
"""
import multiprocessing
import time

from pool_map import slow_square, square


def demo03_apply_async():
    """③ apply_async：异步提交，不阻塞

    apply_async 立即返回 AsyncResult 对象，不等任务完成。
    通过 AsyncResult.get() 获取结果（会阻塞直到结果就绪）。

    适合：提交任务后主进程继续做别的事，最后统一收结果。
    """
    print("\n③ apply_async 异步提交")

    with multiprocessing.Pool(4) as pool:
        # 提交所有任务（不阻塞）
        async_results = [pool.apply_async(slow_square, (x,)) for x in range(6)]

        print("  任务已提交，主进程继续做别的事...")
        time.sleep(0.05)
        print("  主进程做完了，现在收结果")

        # 收结果（每个 get() 等待对应任务完成）
        results = [ar.get(timeout=2) for ar in async_results]

    print("  结果:", results)

    # 回调函数：任务完成时自动调用
    collected = []
    with multiprocessing.Pool(4) as pool:
        for x in range(4):
            pool.apply_async(square, (x,), callback=collected.append)
        pool.close()
        pool.join()   # 等所有异步任务完成
    print("  回调收集:", sorted(collected))


def demo04_imap():
    """④ imap / imap_unordered：惰性版 map

    map 把所有结果放内存再返回列表。
    imap 返回迭代器，每有结果就 yield，适合处理大量任务。
    imap_unordered 不保证顺序，哪个先完成先 yield，延迟更低。
    """
    print("\n④ imap / imap_unordered")

    with multiprocessing.Pool(4) as pool:
        # imap：保持顺序，惰性返回
        print("  imap（保序）:", end=" ")
        for result in pool.imap(square, range(6)):
            print(result, end=" ")
        print()

        # imap_unordered：不保序，先完成先返回
        print("  imap_unordered（不保序）:", end=" ")
        for result in pool.imap_unordered(slow_square, range(6)):
            print(result, end=" ")
        print()


def demo05_context_manager():
    """⑤ with Pool：推荐写法

    with 块结束时自动调用 terminate()，清理工作进程。
    手动管理时需要 pool.close() + pool.join()：
      close()     不再接受新任务
      join()      等待所有已提交任务完成（必须在 close 后调用）
      terminate() 立即终止所有工作进程（强制）
    """
    print("\n⑤ with Pool 上下文管理器")

    # 推荐：with 语句
    with multiprocessing.Pool(2) as pool:
        result = pool.map(square, [1, 2, 3])
    print("  with Pool 结果:", result)

    # 手动管理（等价）
    pool = multiprocessing.Pool(2)
    try:
        result = pool.map(square, [4, 5, 6])
        print("  手动管理结果:", result)
    finally:
        pool.close()
        pool.join()


def main():
    """顺序运行本阶段全部 demo"""
    demo03_apply_async()
    demo04_imap()
    demo05_context_manager()


if __name__ == "__main__":
    main()
