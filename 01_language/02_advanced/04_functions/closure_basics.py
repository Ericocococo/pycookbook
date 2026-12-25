"""闭包阶段 1 —— 自由变量捕获、__closure__ 与 nonlocal

Python 3.12。
运行: python closure_basics.py
（由 03_closure.py 按顺序调用；也可单独运行）

演示：
  ① 最简闭包：自由变量捕获
  ② __closure__ 与 cell 对象：查看闭包捕获的值
  ③ nonlocal：在闭包内赋值自由变量
"""


# ---------------------------------------------------------------------------
# ① 最简闭包
# ---------------------------------------------------------------------------

def outer(message: str):
    """外层函数：message 是自由变量"""
    def inner():
        # inner 捕获了 outer 的局部变量 message
        # 即使 outer 已经 return，message 依然存活
        print(f"  message = {message!r}")
    return inner


def demo01_basic():
    """① 最简闭包：外层返回后，内层仍能访问外层变量"""
    print("① 最简闭包")

    say_hello = outer("hello")
    say_world = outer("world")

    # outer("hello") 已经执行完毕，但 message 还活着
    say_hello()
    say_world()
    # 每个返回的 inner 持有各自独立的 message
    say_hello()


# ---------------------------------------------------------------------------
# ② __closure__ 查看内部结构
# ---------------------------------------------------------------------------

def demo02_inspect_closure():
    """② __closure__：查看闭包捕获了什么"""
    print("\n② 查看 __closure__")

    def make_power(exp):
        def power(base):
            return base ** exp
        return power

    square = make_power(2)
    cube = make_power(3)

    print(f"  square.__closure__: {square.__closure__}")
    # cell_contents 取出 cell 里存的值
    print(f"  square 捕获的 exp: {square.__closure__[0].cell_contents}")
    print(f"  cube   捕获的 exp: {cube.__closure__[0].cell_contents}")

    print(f"  square(4) = {square(4)}")
    print(f"  cube(3)   = {cube(3)}")


# ---------------------------------------------------------------------------
# ③ nonlocal
# ---------------------------------------------------------------------------

def make_counter(start: int = 0, step: int = 1):
    """带状态的计数器：用 nonlocal 修改自由变量"""
    count = start                        # 自由变量

    def increment():
        nonlocal count                   # 声明要修改外层的 count（不声明则赋值会创建局部变量）
        count += step
        return count

    def reset():
        nonlocal count
        count = start

    def current():
        return count                     # 只读不需要 nonlocal

    return increment, reset, current


def demo03_nonlocal():
    """③ nonlocal：在闭包内修改自由变量"""
    print("\n③ nonlocal 计数器")

    inc, reset, cur = make_counter(start=0, step=2)
    print(f"  inc() = {inc()}")          # 2
    print(f"  inc() = {inc()}")          # 4
    print(f"  inc() = {inc()}")          # 6
    print(f"  cur() = {cur()}")          # 6
    reset()
    print(f"  reset 后 cur() = {cur()}") # 0


def main():
    demo01_basic()
    demo02_inspect_closure()
    demo03_nonlocal()


if __name__ == "__main__":
    main()
