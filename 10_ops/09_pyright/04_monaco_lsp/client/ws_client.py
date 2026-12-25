"""
WebSocket 客户端 —— 连接 LSP 桥接服务，发 LSP 请求收响应

掌握：
  - 用 websockets 库连接 LSP 桥接服务
  - 发送 LSP initialize / completion / hover 请求
  - 接收 Pyright 的诊断推送和补全结果

运行方式（在项目根目录）：
  python 10_ops/09_pyright/04_monaco_lsp/client/ws_client.py

依赖：
  pip install websockets
"""

import asyncio

import websockets

from lsp_client import LSPClient


# ──────────────────────────────────────────
# 示例代码内容
# ──────────────────────────────────────────
SAMPLE_CODE = '''
from interface import ntdata, nttrader, nttype, ntconstant

account = nttype.StockAccount("backtest")

ntdata.
ntconstant.
account.
ntdata.get_market_data_ex

bad: int = "hello"
'''


async def main():
    # 连接 WebSocket（两个方案二选一）
    # ws_url = "ws://127.0.0.1:3001"        # 方案一：websockets
    ws_url = "ws://127.0.0.1:3002/lsp"  # 方案二：FastAPI

    async with websockets.connect(ws_url) as ws:
        client = LSPClient(ws)

        # ① 初始化
        await client.initialize()

        # ② 打开文档（使用虚拟路径，桥接层会重写为真实路径）
        uri = "file:///workspace/main.py"
        await client.open_document(uri, SAMPLE_CODE)
        print("\n等待诊断结果...")
        await asyncio.sleep(1)

        # ③ 请求补全（光标在 "ntdata." 的点后面，第 5 行）
        print("\n请求补全（ntdata. 的位置）...")
        items = await client.completion(uri, line=5, char=7)
        for item in items[:5]:
            label = item["label"]
            detail = item.get("detail", "")
            print(f"  · {label}{detail}")
        if items:
            print(f"  ... 共 {len(items)} 项")

        # ④ 请求悬浮文档（光标在 "ntdata.get_market_data_ex" 上，第 8 行）
        print("\n请求悬浮文档（get_market_data_ex）...")
        hover = await client.hover(uri, line=8, char=12)
        if hover and "contents" in hover:
            value = hover["contents"]
            if isinstance(value, dict):
                value = value.get("value", str(value))
            print(f"  {value}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except ConnectionRefusedError:
        print("连接被拒绝，请先启动 LSP 桥接服务：")
        print("  方案一：python 02_lsp_bridge_ws.py --serve")
        print("  方案二：python 03_lsp_bridge_fastapi.py --serve")
