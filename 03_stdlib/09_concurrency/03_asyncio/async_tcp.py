"""asyncio —— 异步 TCP：本地回声服务器

标准库。Python 3.12。
运行: python async_tcp.py（也可由 04_streams.py 顺序调用）

演示：
  ④ asyncio.open_connection：异步 TCP 客户端（本地回声服务器）
"""
import asyncio


def demo04_tcp_echo():
    """④ 异步 TCP：本地回声服务器

    asyncio.start_server  启动 TCP 服务器
    asyncio.open_connection 建立 TCP 客户端连接
    StreamReader / StreamWriter 异步读写字节流
    """
    print("\n④ 异步 TCP 回声服务器")

    async def handle_client(reader, writer):
        """处理每个客户端连接"""
        addr = writer.get_extra_info("peername")
        data = await reader.read(100)
        message = data.decode()
        writer.write(f"回声: {message}".encode())
        await writer.drain()
        writer.close()
        await writer.wait_closed()

    async def client(host, port, message):
        reader, writer = await asyncio.open_connection(host, port)
        writer.write(message.encode())
        await writer.drain()
        data = await reader.read(100)
        writer.close()
        await writer.wait_closed()
        return data.decode()

    async def main():
        # 启动服务器
        server = await asyncio.start_server(handle_client, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        print(f"  服务器启动，端口: {port}")

        async with server:
            # 并发发 3 个请求
            results = await asyncio.gather(
                client("127.0.0.1", port, "hello"),
                client("127.0.0.1", port, "world"),
                client("127.0.0.1", port, "asyncio"),
            )
        for r in results:
            print(f"  {r}")

    asyncio.run(main())


def main():
    """顺序运行本阶段全部 demo"""
    demo04_tcp_echo()


if __name__ == "__main__":
    main()
