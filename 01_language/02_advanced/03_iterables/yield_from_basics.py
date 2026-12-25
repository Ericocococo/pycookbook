"""yield from —— 基础：替代 for-yield、透传 send 与 return 值

Python 3.12。运行: python yield_from_basics.py
入口 04_yield_from.py 按原顺序调用本模块 main()。

yield from <expr> 做了三件事：
  1. 把 <expr> 的每个值原样 yield 给外层调用方（等同于 for x in expr: yield x）
  2. 透传 send() 进来的值到子生成器
  3. 子生成器 return 的值成为 yield from 表达式本身的值

演示：
  ① 替代 for-yield 循环
  ② 透传 send() 值
  ③ 透传 return 值（StopIteration.value）
"""


# ---------------------------------------------------------------------------
# ① 替代 for-yield
# ---------------------------------------------------------------------------

def chain_manual(iterables):
    """手动 for-yield：写起来繁琐，且不透传 send/throw"""
    for it in iterables:
        for item in it:
            yield item


def chain_yield_from(iterables):
    """yield from：等价且更简洁，并自动透传所有通信"""
    for it in iterables:
        yield from it


def demo01_replace_for_yield():
    """① yield from 替代 for-yield"""
    print("① yield from 替代 for-yield")

    data = [[1, 2], [3, 4], [5]]
    print("  chain_manual:     ", list(chain_manual(data)))
    print("  chain_yield_from: ", list(chain_yield_from(data)))

    # 字符串也可以
    print("  展开字符串:", list(chain_yield_from(["hello", "world"])))


# ---------------------------------------------------------------------------
# ② 透传 send()
# ---------------------------------------------------------------------------

def inner_gen():
    """子生成器：接收 send 进来的值并处理"""
    total = 0
    while True:
        value = yield total
        if value is None:
            break
        total += value
    return total                         # return 的值通过 StopIteration 传递


def outer_gen():
    """外层生成器：用 yield from 委托给 inner_gen"""
    result = yield from inner_gen()      # result = inner_gen 的 return 值
    yield f"内层生成器最终累计: {result}"


def demo02_send_passthrough():
    """② send() 透传：外层 send 直达内层"""
    print("\n② send() 透传")

    g = outer_gen()
    print("  next():", next(g))          # 推进到 inner_gen 的第一个 yield，total=0
    print("  send(10):", g.send(10))     # total=10
    print("  send(20):", g.send(20))     # total=30
    print("  send(None):", g.send(None)) # inner 退出，outer yield 结果


# ---------------------------------------------------------------------------
# ③ 子生成器 return 值
# ---------------------------------------------------------------------------

def accumulator(items):
    """子生成器：逐个消费列表，返回总和"""
    total = 0
    for item in items:
        total += item
        yield item                       # 逐个 yield 出去
    return total                         # ← 这个值会赋给 yield from 表达式


def report(items):
    """外层：用 yield from 拿到子生成器的 return 值"""
    total = yield from accumulator(items)
    yield f"合计: {total}"


def demo03_return_value():
    """③ 子生成器 return 值通过 yield from 捕获"""
    print("\n③ return 值透传")

    g = report([10, 20, 30])
    for val in g:
        print(f"  {val}")


def main():
    demo01_replace_for_yield()
    demo02_send_passthrough()
    demo03_return_value()


if __name__ == "__main__":
    main()
