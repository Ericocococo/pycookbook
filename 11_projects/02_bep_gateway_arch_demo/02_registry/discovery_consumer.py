"""02 注册中心内部模块：模拟 bep 周期拉列表与本地缓存转发（DiscoveryConsumer）。"""

import threading
import time

from registry_common import http_json, log, node_ids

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
