"""functools.reduce 实战 —— 嵌套取值、字典合并与函数组合

Python 3.12。
运行: python reduce_scenarios.py（也可由 04_reduce.py 顺序调用）

演示：
  ⑤ 实际场景 A：嵌套字典安全取值
  ⑥ 实际场景 B：合并多个字典
  ⑦ 实际场景 C：函数组合（compose）
"""

import functools
import operator


# ---------------------------------------------------------------------------
# ⑤ 实际场景 A：嵌套字典安全取值
# ---------------------------------------------------------------------------

def demo05_nested_get():
    """⑤ reduce 安全访问嵌套字典"""
    print("\n⑤ 嵌套字典安全取值")

    data = {
        "user": {
            "profile": {
                "address": {
                    "city": "北京",
                    "zip": "100000",
                }
            }
        }
    }

    def deep_get(d: dict, *keys, default=None):
        """用 reduce 逐层取值，任意一层不存在返回 default"""
        try:
            return functools.reduce(lambda obj, key: obj[key], keys, d)
        except (KeyError, TypeError):
            return default

    print(f"  city: {deep_get(data, 'user', 'profile', 'address', 'city')}")
    print(f"  zip:  {deep_get(data, 'user', 'profile', 'address', 'zip')}")
    print(f"  不存在的键: {deep_get(data, 'user', 'settings', 'theme', default='default')}")


# ---------------------------------------------------------------------------
# ⑥ 实际场景 B：合并多个字典
# ---------------------------------------------------------------------------

def demo06_merge_dicts():
    """⑥ reduce 合并多个字典（后者覆盖前者）"""
    print("\n⑥ 合并多个字典")

    defaults = {"debug": False, "log_level": "INFO", "timeout": 30}
    env_config = {"log_level": "WARNING", "db_url": "postgresql://localhost/dev"}
    user_config = {"timeout": 60, "debug": True}

    configs = [defaults, env_config, user_config]

    # 后者覆盖前者（优先级：user > env > defaults）
    merged = functools.reduce(lambda a, b: {**a, **b}, configs)
    print(f"  合并结果:")
    for k, v in merged.items():
        print(f"    {k}: {v!r}")

    # Python 3.9+ 等价写法
    merged2 = functools.reduce(operator.or_, configs)
    print(f"  | 运算符合并: {merged == merged2}")


# ---------------------------------------------------------------------------
# ⑦ 实际场景 C：函数组合
# ---------------------------------------------------------------------------

def demo07_compose():
    """⑦ 用 reduce 实现函数组合（从右到左）"""
    print("\n⑦ 函数组合")

    def compose(*funcs):
        """compose(f, g, h)(x) = f(g(h(x)))，从右到左"""
        return functools.reduce(lambda f, g: lambda x: f(g(x)), funcs)

    strip = str.strip
    upper = str.upper
    exclaim = lambda s: s + "!!!"

    # 从右到左：先 strip，再 upper，再 exclaim
    shout = compose(exclaim, upper, strip)
    result = shout("  hello, world  ")
    print(f"  shout('  hello, world  ') = {result!r}")

    # 管道（从左到右）
    def pipe(*funcs):
        return functools.reduce(lambda f, g: lambda x: g(f(x)), funcs)

    whisper = pipe(strip, upper, exclaim)
    print(f"  pipe 版本（同样效果）: {whisper('  hello, world  ')!r}")


def main():
    """顺序运行本阶段全部 demo"""
    demo05_nested_get()
    demo06_merge_dicts()
    demo07_compose()


if __name__ == "__main__":
    main()
