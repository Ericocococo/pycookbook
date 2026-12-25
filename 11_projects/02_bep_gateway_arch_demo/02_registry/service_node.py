"""02 注册中心内部模块：模拟 bes 节点（ServiceNode）与服务侧注册线程（Registrar）。"""

import threading

from registry_common import http_json, log, start_http, stop_http

# ---------------- ServiceNode（模拟 bes）+ Registrar（服务侧注册线程） ----------------
class ServiceNode:
    """模拟 bes 计算节点：/health、/api/status、/api/compute + 自带 Registrar 周期注册。"""
    def __init__(self, name: str):
        self.name = name
        self.served_count = 0
        self._server = self._http_thread = self.registrar = None
    def start(self, registry_url: str):
        self._server, self._http_thread = start_http(self)
        self.port = self._server.server_address[1]
        self.node_id = f"quant_bes.{self.name}:{self.port}"
        log(f"Node-{self.name}", f"启动: http://127.0.0.1:{self.port}（node_id={self.node_id}）")
        self.registrar = Registrar(self, registry_url)
        self.registrar.start()
    def stop(self):
        # 模拟进程退出：停止注册线程与 HTTP 服务，不发注销请求
        if self._server is None:
            return
        if self.registrar is not None:
            self.registrar.stop()
            self.registrar = None
        stop_http(self._server, self._http_thread)
        self._server = self._http_thread = None
        log(f"Node-{self.name}", "已停止（模拟进程退出：心跳停止、/health 不再响应；无注销请求）")
    def handle(self, path: str, data):
        if data is not None:  # POST /api/compute
            self.served_count += 1
            return 200, {"status": 0, "msg": "success", "served_by": self.name,
                         "node_id": self.node_id, "served_count": self.served_count}
        if path == "/health":
            return 200, {"status": 0, "msg": "healthy", "node_id": self.node_id}
        return 200, {"status": 0, "msg": "success", "data": {  # GET /api/status
            "node_id": self.node_id, "served_count": self.served_count}}

class Registrar:
    """服务侧注册线程（模拟 CServerRegistExecuter）：每 0.4s POST 注册，兼作心跳。"""
    def __init__(self, node: ServiceNode, registry_url: str):
        self.node, self.registry_url = node, registry_url
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)
    def start(self): self._thread.start()
    def stop(self):
        self._stop.set()
        self._thread.join(timeout=2.0)
    def _loop(self):
        payload = {"server_protocol": "http", "server_host": "127.0.0.1",
                   "server_port": self.node.port, "server_type": "backtest",
                   "node_id": self.node.node_id}
        while not self._stop.is_set():
            http_json("POST", self.registry_url + "/api/register_server", payload, timeout=0.8)
            self._stop.wait(0.4)
