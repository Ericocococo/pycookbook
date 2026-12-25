"""sys 解释器内部机制 —— 引用计数、对象大小、递归深度

标准库。Python 3.12。
运行: python internals_memory.py
（由 05_internals.py 按顺序调用；也可单独运行）

演示：
  ① sys.getrefcount：引用计数（注意：调用时额外 +1）
  ② sys.getsizeof：各类型对象大小（浅层，不递归子对象）
  ③ sys.getrecursionlimit / sys.setrecursionlimit：递归深度限制
"""
import sys


def demo01_refcount():
    """① sys.getrefcount：引用计数（注意：调用时额外 +1）"""
    print("① sys.getrefcount —— 引用计数")
    print("  注意：getrefcount(obj) 调用本身会持有一个临时引用，")
    print("  所以返回值总比你实际能数到的引用多 1。")
    print()

    a = [1, 2, 3]
    rc1 = sys.getrefcount(a)
    print("  只有 a 一个引用时 refcount:", rc1,
          "（预期 2 = 变量 a + getrefcount 调用的临时引用）")

    b = a                              # b 也指向同一个列表
    rc2 = sys.getrefcount(a)
    print("  b = a 后          refcount:", rc2, "（预期 3 = a + b + 临时引用）")

    del b                              # 删除 b 引用
    rc3 = sys.getrefcount(a)
    print("  del b 后          refcount:", rc3, "（回到", rc1, "）")

    container = []
    container.append(a)               # 列表内部持有一个引用
    rc4 = sys.getrefcount(a)
    print("  a 进列表后        refcount:", rc4, "（再 +1 = 列表内引用）")


def demo02_getsizeof():
    """② sys.getsizeof：各类型对象大小（浅层，不递归子对象）"""
    print("② sys.getsizeof —— 对象字节大小（浅层）")
    objects = [
        ("int 0",          0),
        ("int 1000",       1000),
        ("int 10**100",    10**100),         # 大整数（任意精度）
        ("str ''",         ""),
        ("str 'hello'",    "hello"),
        ("str '中文'",     "中文"),
        ("bytes b''",      b""),
        ("bytes b'hello'", b"hello"),
        ("list []",        []),
        ("list [1,2,3]",   [1, 2, 3]),
        ("dict {}",        {}),
        ("dict {'a':1}",   {"a": 1}),
        ("tuple ()",       ()),
        ("tuple (1,2,3)",  (1, 2, 3)),
        ("set()",          set()),
        ("bool True",      True),
        ("None",           None),
    ]
    for label, obj in objects:
        print(f"  {label:<20}: {sys.getsizeof(obj):>6} 字节")

    print()
    print("  注意: list/dict/set 返回的是容器壳本身的大小（指针数组+元数据），")
    print("  内部每个元素对象的大小不计入其中（浅层计算）。")
    print("  若要深层统计，需递归调用或使用 pympler / objgraph 等三方工具。")


def demo03_recursion():
    """③ sys.getrecursionlimit / sys.setrecursionlimit：递归深度限制"""
    print("③ 递归深度限制")
    original_limit = sys.getrecursionlimit()
    print("  默认递归深度限制:", original_limit)  # 通常 1000

    # 临时降低限制，方便演示 RecursionError（避免真正打爆调用栈）
    sys.setrecursionlimit(60)
    print("  临时设为 60")

    def recurse(n: int) -> int:
        """无穷递归，用于触发 RecursionError"""
        return recurse(n + 1)

    try:
        recurse(0)
    except RecursionError as e:
        print("  捕获 RecursionError:", type(e).__name__)

    # 必须恢复，否则后续代码受影响
    sys.setrecursionlimit(original_limit)
    print("  已恢复默认限制:", sys.getrecursionlimit())
    print()
    print("  实践建议:")
    print("    不要轻易大幅提高递归限制（会增大栈溢出风险）")
    print("    深递归场景改用迭代（循环 + 显式栈）或 sys.setrecursionlimit 适度调大")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_refcount()
    print()
    demo02_getsizeof()
    print()
    demo03_recursion()


if __name__ == "__main__":
    main()
