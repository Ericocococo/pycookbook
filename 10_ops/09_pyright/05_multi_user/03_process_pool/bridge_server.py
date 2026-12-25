"""阶段3：Pyright 进程池 —— FastAPI 路由与生命周期

内部模块，不单独运行；由 bridge.py 导入 app 并启动。
"""

import json
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from pyright_worker import PyrightWorker

POOL_SIZE = 3


# ──────────────────────────────────────────
# 进程池
# ──────────────────────────────────────────
_workers: list[PyrightWorker] = []
_session_to_worker: dict[str, PyrightWorker] = {}


def _pick_worker() -> PyrightWorker:
    return min(_workers, key=lambda w: w.load)


@asynccontextmanager
async def lifespan(app):
    print(f"[阶段3] 启动 {POOL_SIZE} 个 Pyright Worker")
    for i in range(POOL_SIZE):
        worker = PyrightWorker(i)
        await worker.initialize()
        worker.ensure_reader()
        _workers.append(worker)
    print(f"[阶段3] 所有 Worker 就绪")
    yield


app = FastAPI(title="阶段3：Pyright 进程池", lifespan=lifespan)


@app.get("/status")
async def status():
    return {
        "pool_size": POOL_SIZE,
        "workers": [{"id": w.worker_id, "sessions": w.load} for w in _workers],
    }


# ──────────────────────────────────────────
# WebSocket 端点
# ──────────────────────────────────────────
@app.websocket("/lsp")
async def lsp_endpoint(ws: WebSocket):
    await ws.accept()
    session_id = uuid.uuid4().hex[:8]

    worker = _pick_worker()
    worker.sessions[session_id] = ws
    _session_to_worker[session_id] = worker
    worker.ensure_reader()
    print(f"[阶段3] session={session_id} → Worker-{worker.worker_id}（负载 {worker.load}）")

    try:
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            method = msg.get("method", "")

            if method == "initialize":
                resp = {
                    "jsonrpc": "2.0",
                    "id": msg.get("id"),
                    "result": worker.init_result.get("result", {"capabilities": {}}),
                }
                await ws.send_text(json.dumps(resp, ensure_ascii=False))
                continue

            if method == "initialized":
                continue

            worker.send_to_pyright(session_id, msg)

    except WebSocketDisconnect:
        pass
    finally:
        worker.close_session(session_id)
        _session_to_worker.pop(session_id, None)
        print(f"[阶段3] session={session_id} 断开，Worker-{worker.worker_id} 剩余 {worker.load}")
