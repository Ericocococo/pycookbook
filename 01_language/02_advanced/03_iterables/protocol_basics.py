"""迭代协议 —— 基础：for 循环等价展开与手写迭代器

Python 3.12。运行: python protocol_basics.py
入口 01_protocol.py 按原顺序调用本模块 main()。

for 循环的本质是两次协议调用：
  1. iter(obj)  → 调用 obj.__iter__()，得到迭代器
  2. next(it)   → 重复调用 it.__next__()，直到 StopIteration

演示：
  ① for 循环等价展开（手动 iter/next）
  ② 手写迭代器类（__iter__ + __next__）
"""


# ---------------------------------------------------------------------------
# ① for 循环等价展开
# ---------------------------------------------------------------------------

def demo01_for_equivalent():
    """① for 的本质：iter() + next() 循环"""
    print("① for 循环等价展开")

    data = [10, 20, 30]

    # Python 实际执行的等价逻辑
    it = iter(data)                      # 调用 data.__iter__()
    while True:
        try:
            item = next(it)              # 调用 it.__next__()
            print(f"  item: {item}")
        except StopIteration:
            break                        # 生成完毕，退出循环


# ---------------------------------------------------------------------------
# ② 手写迭代器类
# ---------------------------------------------------------------------------

class CountDown:
    """从 n 倒数到 1 的迭代器。

    同一个对象既是 Iterable 也是 Iterator——__iter__ 返回 self。
    """

    def __init__(self, n: int):
        self.n = n
        self._current = n

    def __iter__(self):
        # 迭代器的 __iter__ 惯例返回 self
        return self

    def __next__(self) -> int:
        if self._current <= 0:
            raise StopIteration          # 发出"结束"信号
        value = self._current
        self._current -= 1
        return value


def demo02_custom_iterator():
    """② 手写迭代器类：CountDown"""
    print("\n② 手写迭代器 CountDown")

    cd = CountDown(5)
    for n in cd:
        print(f"  {n}")

    # 迭代器只能走一遍——消耗完后再迭代什么都没有
    print("  再次迭代（已耗尽）:", list(CountDown(3).__iter__().__iter__()))
    cd2 = CountDown(3)
    list(cd2)                            # 耗尽
    print("  耗尽后 list():", list(cd2))


def main():
    demo01_for_equivalent()
    demo02_custom_iterator()


if __name__ == "__main__":
    main()
