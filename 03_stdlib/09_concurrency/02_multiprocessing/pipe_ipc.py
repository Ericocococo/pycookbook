"""multiprocessing —— Pipe 进程间通信：基础与双向通信

标准库。Python 3.12。
运行: python pipe_ipc.py（也可由 03_queue_pipe.py 顺序调用）

Pipe 是两个端点的双向管道，速度比 Queue 快，但只适合两个进程。

演示：
  ③ Pipe：双向管道
  ④ Pipe 双向通信
"""
import multiprocessing


def _pipe_child(conn):
    """demo03 的子进程目标：收到消息后回一条回复"""
    msg = conn.recv()
    print(f"  [子进程] 收到: {msg!r}")
    conn.send(f"回复: {msg}")
    conn.close()


def demo03_pipe_basic():
    """③ Pipe：双向管道

    术语：
      Pipe()  返回 (conn1, conn2) 两个连接端点
      send(obj)  发送对象（内部 pickle 序列化）
      recv()     接收对象（阻塞直到有数据）
      close()    关闭端点

    Pipe 速度比 Queue 快（没有锁开销），但只适合两个进程一对一通信。
    注意：同一端点不能多进程同时读写（不安全），多对多用 Queue。
    """
    print("\n③ Pipe 基础")

    parent_conn, child_conn = multiprocessing.Pipe()

    p = multiprocessing.Process(target=_pipe_child, args=(child_conn,))
    p.start()
    child_conn.close()   # 父进程关掉子进程那一端（重要！否则 recv 可能阻塞）

    parent_conn.send("你好，子进程")
    reply = parent_conn.recv()
    print(f"  [父进程] 收到回复: {reply!r}")
    parent_conn.close()
    p.join()


def _ping_pong(conn, name, n):
    """乒乓通信：收到消息后回一条"""
    for i in range(n):
        msg = conn.recv()
        print(f"  [{name}] 收到: {msg}")
        conn.send(f"{name}回应{i}")
    conn.close()


def demo04_pipe_bidirectional():
    """④ Pipe 双向通信

    Pipe 默认双向（duplex=True），两端都可以 send/recv。
    适合实现请求-响应模式。
    """
    print("\n④ Pipe 双向通信")

    conn1, conn2 = multiprocessing.Pipe(duplex=True)

    p = multiprocessing.Process(target=_ping_pong, args=(conn2, "子进程", 3))
    p.start()
    conn2.close()   # 父进程关掉子进程那端

    for i in range(3):
        conn1.send(f"父进程消息{i}")
        reply = conn1.recv()
        print(f"  [父进程] 收到回复: {reply}")

    conn1.close()
    p.join()


def main():
    """顺序运行本阶段全部 demo"""
    demo03_pipe_basic()
    demo04_pipe_bidirectional()


if __name__ == "__main__":
    main()
