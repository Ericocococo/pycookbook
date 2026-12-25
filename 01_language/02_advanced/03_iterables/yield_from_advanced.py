"""yield from —— 进阶：透传 throw、树形扁平化、生成器协程链

Python 3.12。运行: python yield_from_advanced.py
入口 04_yield_from.py 按原顺序调用本模块 main()。

演示：
  ④ 透传 throw()
  ⑤ 实际场景：树形结构扁平化
  ⑥ 实际场景：生成器协程链
"""


# ---------------------------------------------------------------------------
# ④ throw() 透传
# ---------------------------------------------------------------------------

def resilient_inner():
    """子生成器：能处理外部注入的 ValueError"""
    try:
        while True:
            yield "ok"
    except ValueError as e:
        yield f"inner 捕获: {e}"


def resilient_outer():
    """外层：yield from 把 throw 透传给 inner"""
    yield from resilient_inner()


def demo04_throw_passthrough():
    """④ throw() 透传到子生成器"""
    print("\n④ throw() 透传")

    g = resilient_outer()
    print(" ", next(g))                          # ok
    print(" ", g.throw(ValueError, "外部注入"))  # inner 捕获: 外部注入


# ---------------------------------------------------------------------------
# ⑤ 实际场景：树形结构扁平化
# ---------------------------------------------------------------------------

def flatten(nested):
    """递归展开任意深度的嵌套可迭代对象（字符串除外）"""
    for item in nested:
        if isinstance(item, (list, tuple)):
            yield from flatten(item)     # 递归委托
        else:
            yield item


def demo05_flatten_tree():
    """⑤ 实际场景：递归 yield from 展开嵌套结构"""
    print("\n⑤ 树形结构扁平化")

    tree = [1, [2, [3, 4], 5], [6, 7], 8]
    print("  原始:", tree)
    print("  展平:", list(flatten(tree)))

    # 混合元组和列表
    mixed = (1, [2, (3, [4, 5])], 6)
    print("  混合:", list(flatten(mixed)))


# ---------------------------------------------------------------------------
# ⑥ 实际场景：协程链（生产者 → 过滤 → 消费者）
# ---------------------------------------------------------------------------

def producer(items):
    """生产者：yield 原始数据"""
    for item in items:
        yield item


def even_filter(source):
    """中间件：只通过偶数"""
    for item in source:
        if item % 2 == 0:
            yield item


def squarer(source):
    """变换：平方"""
    yield from (x * x for x in source)


def demo06_pipeline():
    """⑥ 生成器协程链：各阶段用 yield from 串联"""
    print("\n⑥ 生成器协程链")

    data = range(1, 11)
    pipeline = squarer(even_filter(producer(data)))

    print("  偶数的平方:", list(pipeline))


def main():
    demo04_throw_passthrough()
    demo05_flatten_tree()
    demo06_pipeline()


if __name__ == "__main__":
    main()
