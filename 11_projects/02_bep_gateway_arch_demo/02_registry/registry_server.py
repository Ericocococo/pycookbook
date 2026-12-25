"""02 注册中心内部模块：模拟 be_center 注册表（注册、心跳续期、列表查询与探活摘除）。"""

import threading
import time

from registry_common import ALLOWED_SERVER_TYPES, http_json, log, start_http, stop_http

# ---------------- RegistryServer（模拟 be_center 注册表部分） ----------------
class RegistryServer:
    """模拟 be_center 注册表：注册 / 心跳续期、列表查询、后台探活摘除。"""
    heartbeat_interval, check_interval, health_timeout = 1.0, 0.2, 0.5
    def __init__(self):
        self._lock = threading.Lock()
        self._servers = {}  # server_url -> 节点记录（含 active_time）
        self._stop = threading.Event()
        self._server = self._http_thread = self._health_thread = None
    def start(self):
        self._server, self._http_thread = start_http(self)
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"
        self._health_thread = threading.Thread(target=self._health_loop, daemon=True)
        self._health_thread.start()
        log("Registry", f"注册中心启动: {self.url}（heartbeat={self.heartbeat_interval}s）")
    def stop(self):
        if self._server is None:
            return
        self._stop.set()
        stop_http(self._server, self._http_thread)
        self._health_thread.join(timeout=2.0)
        self._server = self._http_thread = self._health_thread = None
        log("Registry", "注册中心已停止（不再接受注册与列表查询）")
    def list_servers(self):
        with self._lock:
            return sorted((dict(r) for r in self._servers.values()), key=lambda r: r["node_id"])
    def handle(self, path: str, data):
        """GET 返回列表；POST 注册 / 心跳：校验 server_type 白名单并刷新 active_time。"""
        if data is None:  # GET /api/server/query_server_list
            return 200, {"status": 0, "msg": "success", "data": {"servers": self.list_servers()}}
        server_type = data.get("server_type", "backtest")  # POST /api/register_server
        if server_type not in ALLOWED_SERVER_TYPES:
            return 400, {"status": -1, "msg": f"invalid server_type: {server_type}"}
        host, port = data.get("server_host", "127.0.0.1"), data["server_port"]
        node_id = data.get("node_id") or host
        url = f"{data.get('server_protocol', 'http')}://{host}:{port}"
        with self._lock:
            record = self._servers.get(url)
            if record is None:
                self._servers[url] = {"server_url": url, "server_type": server_type,
                                      "node_id": node_id, "active_time": time.time()}
                log("Registry", f"新节点注册: {node_id} type={server_type} url={url}")
            else:
                record["active_time"] = time.time()  # 重复注册只续期
        return 200, {"status": 0, "msg": "服务器注册成功"}
    def _health_loop(self):
        """后台线程：active_time 过期才 GET /health 探活，失败即摘除。"""
        while not self._stop.wait(self.check_interval):
            now = time.time()
            with self._lock:
                snapshot = [dict(record) for record in self._servers.values()]
            for record in snapshot:
                age = now - record["active_time"]
                if age < self.heartbeat_interval:
                    continue  # 心跳还新，跳过探活
                url = record["server_url"]
                code, _ = http_json("GET", url + "/health", timeout=self.health_timeout)
                if code == 200:
                    continue
                with self._lock:
                    self._servers.pop(url, None)
                log("Registry", f"节点 {record['node_id']} 心跳超时（{age:.2f}s > "
                                f"{self.heartbeat_interval:.1f}s）且 /health 探活失败 → 摘除")
