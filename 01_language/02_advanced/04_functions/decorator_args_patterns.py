"""带参装饰器阶段 2 —— 权限控制与简化缓存

Python 3.12。
运行: python decorator_args_patterns.py
（由 05_decorator_args.py 按顺序调用；也可单独运行）

演示：
  ③ 实用 demo B：权限控制
  ④ 实用 demo C：缓存（简化版，理解 functools.lru_cache 的原理）
"""

import functools


# ---------------------------------------------------------------------------
# ③ 权限控制
# ---------------------------------------------------------------------------

# 模拟当前登录用户角色
CURRENT_USER_ROLE = "user"


def require_role(*allowed_roles: str):
    """权限装饰器：只允许指定角色调用"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if CURRENT_USER_ROLE not in allowed_roles:
                raise PermissionError(
                    f"{func.__name__} 需要角色 {allowed_roles}，"
                    f"当前角色: {CURRENT_USER_ROLE!r}"
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator


@require_role("admin", "superuser")
def delete_user(user_id: int):
    print(f"  删除用户 {user_id}")


@require_role("user", "admin", "superuser")
def view_profile(user_id: int):
    print(f"  查看用户 {user_id} 的主页")


def demo03_permission():
    """③ 权限控制装饰器"""
    print("\n③ 权限控制")
    global CURRENT_USER_ROLE

    CURRENT_USER_ROLE = "user"
    view_profile(42)                    # 允许
    try:
        delete_user(42)                 # 被拦截
    except PermissionError as e:
        print(f"  PermissionError: {e}")

    CURRENT_USER_ROLE = "admin"
    delete_user(42)                     # 允许


# ---------------------------------------------------------------------------
# ④ 简化版缓存（理解 lru_cache 原理）
# ---------------------------------------------------------------------------

def simple_cache(maxsize: int = 128):
    """简化版缓存装饰器（不含 LRU 淘汰，仅演示原理）"""
    def decorator(func):
        cache: dict = {}

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # 把参数转成可哈希的 key
            key = (args, tuple(sorted(kwargs.items())))
            if key not in cache:
                if len(cache) >= maxsize:
                    # 简单策略：满了就清空（真实 LRU 更复杂）
                    cache.clear()
                    print(f"  [cache] 已满，清空")
                cache[key] = func(*args, **kwargs)
                print(f"  [cache] miss  → 计算 {func.__name__}{args}")
            else:
                print(f"  [cache] hit   → 命中 {func.__name__}{args}")
            return cache[key]

        wrapper.cache = cache           # 暴露 cache 供外部检查
        return wrapper
    return decorator


@simple_cache(maxsize=4)
def expensive(n: int) -> int:
    """模拟耗时计算"""
    return n * n


def demo04_cache():
    """④ 简化版缓存，理解 lru_cache 原理"""
    print("\n④ 简化版缓存")
    for n in [3, 5, 3, 7, 5, 9]:
        print(f"  expensive({n}) = {expensive(n)}")


def main():
    demo03_permission()
    demo04_cache()


if __name__ == "__main__":
    main()
