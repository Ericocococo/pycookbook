"""functools.partial 实战 —— 预配置请求、批量校验与 partialmethod

Python 3.12。
运行: python partial_scenarios.py（也可由 01_partial.py 顺序调用）

演示：
  ⑤ 实际场景 A：预配置请求函数
  ⑥ 实际场景 B：批量生成专用函数
  ⑦ partialmethod：用于类方法
"""

import functools


# ---------------------------------------------------------------------------
# ⑤ 实际场景 A：预配置请求
# ---------------------------------------------------------------------------

def http_request(url: str, method: str = "GET", timeout: int = 30,
                 headers: dict | None = None) -> dict:
    """模拟 HTTP 请求（真实场景用 requests / httpx）"""
    headers = headers or {}
    return {
        "url": url,
        "method": method,
        "timeout": timeout,
        "headers": headers,
    }


def demo05_preconfigured_request():
    """⑤ 预配置 HTTP 客户端"""
    print("\n⑤ 预配置请求函数")

    BASE = "https://api.example.com"
    AUTH_HEADERS = {"Authorization": "Bearer token123"}

    # 预绑定公共参数
    api_get = functools.partial(
        http_request,
        method="GET",
        timeout=10,
        headers=AUTH_HEADERS,
    )
    api_post = functools.partial(
        http_request,
        method="POST",
        timeout=30,
        headers=AUTH_HEADERS,
    )

    r1 = api_get(f"{BASE}/users")
    r2 = api_post(f"{BASE}/orders")

    print(f"  GET  {r1['url']}  timeout={r1['timeout']}s")
    print(f"  POST {r2['url']}  timeout={r2['timeout']}s")


# ---------------------------------------------------------------------------
# ⑥ 实际场景 B：批量生成专用函数
# ---------------------------------------------------------------------------

def validate(value, min_val, max_val, name: str = "值") -> str:
    if min_val <= value <= max_val:
        return f"{name}={value} ✓"
    return f"{name}={value} ✗ (范围 [{min_val}, {max_val}])"


def demo06_batch_generate():
    """⑥ 用 partial 批量生成专用函数"""
    print("\n⑥ 批量生成专用校验函数")

    validators = {
        "age":      functools.partial(validate, min_val=0,   max_val=120, name="年龄"),
        "score":    functools.partial(validate, min_val=0,   max_val=100, name="分数"),
        "tax_rate": functools.partial(validate, min_val=0.0, max_val=1.0, name="税率"),
    }

    test_data = {
        "age":      [25, -1, 150],
        "score":    [85, 101],
        "tax_rate": [0.13, 1.5],
    }

    for field, fn in validators.items():
        for val in test_data[field]:
            print(f"  {fn(val)}")


# ---------------------------------------------------------------------------
# ⑦ partialmethod
# ---------------------------------------------------------------------------

def demo07_partialmethod():
    """⑦ partialmethod：绑定类方法的默认参数"""
    print("\n⑦ partialmethod")

    class Cell:
        def __init__(self):
            self._alive = False

        def set_state(self, state: bool):
            self._alive = state

        # partialmethod 创建专用方法
        set_alive = functools.partialmethod(set_state, True)
        set_dead  = functools.partialmethod(set_state, False)

        @property
        def alive(self):
            return self._alive

    c = Cell()
    c.set_alive()
    print(f"  set_alive() → {c.alive}")
    c.set_dead()
    print(f"  set_dead()  → {c.alive}")


def main():
    """顺序运行本阶段全部 demo"""
    demo05_preconfigured_request()
    demo06_batch_generate()
    demo07_partialmethod()


if __name__ == "__main__":
    main()
