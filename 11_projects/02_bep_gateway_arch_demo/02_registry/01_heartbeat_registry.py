"""02 注册中心：心跳注册、拉取发现与健康检查摘除（对应 be_center + bep 拉列表）。
Python 3.11+，仅用标准库；运行 $PY 01_heartbeat_registry.py（$PY 见同目录 README）。
演示：① 启动 registry + A + B：周期注册 + 拉列表缓存 + 缓存转发 compute；
  ② 停 B（不发注销）→ 心跳超时 + /health 探活失败 → 摘除；③ 启动 C → 自动发现；
  ④ 停 registry → consumer 保留 last-good 缓存继续转发，并打印【事实校正】。
对应真实项目（quant.core.frame）：CServerRegistExecuter（biz_util.py）、
RegisterServerHandler / QueryServerListHandler / CBackendServerManager（proxy.py）。
说明：节点用线程 + 127.0.0.1 临时端口模拟；demo 周期为心跳 1.0s、注册 0.4s、检查 0.2s、
拉取 0.3s（真实默认 10s / 5s / 3s）；④ 的 last-good 是教学改进，真实代码会清空本地列表。
"""

import argparse
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# 基线 dev_5.03 白名单仅内部三类；_OPENER 绕开系统代理，确保 127.0.0.1 直连
ALLOWED_SERVER_TYPES = ("backtest", "cache_update", "proxy")
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
_T0 = time.monotonic()
_LOG_LOCK = threading.Lock()
# ---------------- 通用工具：日志、HTTP 客户端、等待 ----------------
def force_utf8_stdio() -> None:
    """Windows 重定向时默认本地编码，统一改为 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

def log(tag: str, message: str) -> None:
    """带相对启动时间的时间线输出，多线程安全。"""
    with _LOG_LOCK:
        print(f"[t={time.monotonic() - _T0:5.2f}s] [{tag}] {message}", flush=True)

def http_json(method: str, url: str, payload=None, timeout: float = 1.0):
    """发 JSON 请求，返回 (状态码或 None, dict)；连接失败 / 超时返回 (None, None)。"""
    try:
        data = None if payload is None else json.dumps(payload).encode()
        headers = {} if payload is None else {"Content-Type": "application/json"}
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        with _OPENER.open(request, timeout=timeout) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, {}
    except (OSError, ValueError):
        return None, None

def wait_until(predicate, timeout: float, interval: float = 0.05) -> bool:
    """轮询等待条件成立，返回是否在超时前成立。"""
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        time.sleep(interval)
    return predicate()

def node_ids(records) -> list[str]:
    return sorted(record["node_id"] for record in records)

# ---------------- HTTP 基础设施：线程内服务 + 公共 JSON handler ----------------
class _Server(ThreadingHTTPServer):
    """线程内 HTTP 服务：daemon 线程，静默断连噪声。"""
    daemon_threads = allow_reuse_address = True
    def handle_error(self, request, client_address): return

class _Handler(BaseHTTPRequestHandler):
    """公共 handler：关闭访问日志，GET / POST 交给 owner.handle。"""
    def log_message(self, format, *args): return
    def do_GET(self):
        self._reply(*self.server.owner.handle(self.path.split("?", 1)[0], None))
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self._reply(*self.server.owner.handle(self.path.split("?", 1)[0],
                                              json.loads(raw) if raw else {}))
    def _reply(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def start_http(owner):
    server = _Server(("127.0.0.1", 0), _Handler)
    server.owner = owner
    thread = threading.Thread(target=lambda: server.serve_forever(0.05), daemon=True)
    thread.start()
    return server, thread

def stop_http(server, thread) -> None:
    server.shutdown()
    server.server_close()
    thread.join(timeout=2.0)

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

# ---------------- DiscoveryConsumer（模拟 bep 拉列表 + 本地缓存） ----------------
class DiscoveryConsumer:
    """模拟 bep：周期拉列表更新本地缓存；compute() 只读缓存转发，不访问注册中心。"""
    pull_interval, pull_timeout, compute_timeout = 0.3, 0.5, 1.5
    def __init__(self, registry_url: str):
        self.registry_url = registry_url
        self._lock = threading.Lock()
        self._cache = {}  # server_url -> 节点记录
        self._offset = 0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self.last_pull_error = ""  # 最近一次拉取失败原因；成功后清空
    def start(self): self._thread.start()
    def stop(self):
        self._stop.set()
        self._thread.join(timeout=2.0)
    def cached_ids(self) -> list[str]:
        with self._lock:
            return sorted(r["node_id"] for r in self._cache.values())
    def compute(self, payload):
        """用本地缓存选一个 backtest 节点转发 POST /api/compute；不访问注册中心。"""
        with self._lock:
            candidates = sorted((r for r in self._cache.values()
                                 if r["server_type"] == "backtest"), key=lambda r: r["node_id"])
            record = candidates[self._offset % len(candidates)]
            self._offset += 1
        code, body = http_json("POST", record["server_url"] + "/api/compute", payload,
                               timeout=self.compute_timeout)
        ok = code == 200 and isinstance(body, dict) and body.get("status") == 0
        return {"ok": ok, "code": code, "body": body}
    def _loop(self):
        while not self._stop.is_set():
            started = time.monotonic()
            self._pull_once()
            self._stop.wait(max(0.0, self.pull_interval - (time.monotonic() - started)))
    def _pull_once(self):
        code, body = http_json("GET", self.registry_url + "/api/server/query_server_list",
                               timeout=self.pull_timeout)
        if code != 200 or not isinstance(body, dict) or body.get("status") != 0:
            reason = "连接失败/超时" if code is None else f"HTTP {code}"
            with self._lock:
                was_failed = self.last_pull_error != ""
                self.last_pull_error = reason
                cached = sorted(r["node_id"] for r in self._cache.values())
            if not was_failed:
                log("Consumer", f"拉取注册中心失败（{reason}）→ 保留 last-good 缓存"
                                f"（{len(cached)} 个）: {cached}")
            return
        servers = [s for s in body["data"]["servers"] if s.get("server_type") != "proxy"]
        new_cache = {s["server_url"]: s for s in servers}
        with self._lock:
            changed = set(self._cache) != set(new_cache)
            self._cache = new_cache
            self.last_pull_error = ""
        if changed:
            log("Consumer", f"拉取服务列表（共 {len(new_cache)} 个）: "
                            f"{node_ids(new_cache.values())}")

# ---------------- 演示脚本：四个场景 + 事实校正 ----------------
def describe_compute(result: dict) -> str:
    if result["ok"]:
        body = result["body"]
        return f"served_by={body.get('served_by')} HTTP {result['code']}"
    return f"失败（HTTP {result['code']}）"

def run_demo() -> int:
    nodes = {}
    registry = consumer = None
    try:
        registry = RegistryServer()
        registry.start()
        for name in ("A", "B"):
            nodes[name] = ServiceNode(name)
            nodes[name].start(registry.url)
        consumer = DiscoveryConsumer(registry.url)
        consumer.start()
        wait_until(lambda: len(registry.list_servers()) == len(consumer.cached_ids()) == 2, 1.5)
        result = consumer.compute({"task": "condition_choose_stock", "seq": 1})
        log("场景①", f"registry={node_ids(registry.list_servers())} "
                     f"consumer={consumer.cached_ids()}；compute → {describe_compute(result)}")
        started = time.monotonic()
        nodes["B"].stop()
        wait_until(lambda: consumer.cached_ids() == [nodes["A"].node_id], 4.0)
        log("场景②", f"B 停止 {time.monotonic() - started:.2f}s 后 registry="
                     f"{node_ids(registry.list_servers())} consumer={consumer.cached_ids()}")
        started = time.monotonic()
        nodes["C"] = ServiceNode("C")
        nodes["C"].start(registry.url)
        expected = sorted([nodes["A"].node_id, nodes["C"].node_id])
        wait_until(lambda: sorted(consumer.cached_ids()) == expected, 1.5)
        log("场景③", f"C 启动 {time.monotonic() - started:.2f}s 后发现: {consumer.cached_ids()}")
        registry.stop()
        wait_until(lambda: consumer.last_pull_error != "", 1.5)
        log("场景④", f"拉取失败（{consumer.last_pull_error}）仍保留缓存: {consumer.cached_ids()}")
        results = [consumer.compute({"task": "condition_choose_stock", "seq": s}) for s in (1, 2)]
        for seq, item in enumerate(results, 1):
            log("场景④", f"compute #{seq} → {describe_compute(item)}")
        print(
            "\n【事实校正】真实 CBackendServerManager._update_servers_from_config_centers\n"
            "  汇总各 center 结果：全部不可达 / 非 200 / status != 0 / 返回空列表 → 并集为空 →\n"
            "  本地 server_map、backtest_servers 被清空；下一次拉取失败后 bep 返回 HTTP 503\n"
            "  （No available backend servers）。“be_center 不在请求热路径上”只在拉取成功且列表\n"
            "  非空时成立；本 demo 保留 last-good 是教学改进，自研需补重试、缓存与降级。"
        )
        print("结论：周期注册 + 拉列表缓存支撑动态发现；无注销靠心跳过期 + /health 摘除；"
              "有 K8s / Consul / Nacos / 云 LB 时不必自研。")
        return 0 if all(item["ok"] for item in results) else 1
    finally:
        if consumer is not None:
            consumer.stop()
        for node in nodes.values():
            node.stop()
        if registry is not None:
            registry.stop()
        log("清理", "所有逻辑节点、consumer、registry 已停止；线程与端口已释放")

def main() -> int:
    force_utf8_stdio()
    parser = argparse.ArgumentParser(description="演示注册中心：心跳注册、摘除、发现与缓存转发")
    parser.parse_args()
    try:
        return run_demo()
    except KeyboardInterrupt:
        print("\n已中断")
        return 130

if __name__ == "__main__":
    sys.exit(main())
