"""sys 解释器内部机制 —— 驻留、关闭阶段、异常信息

标准库。Python 3.12。
运行: python internals_runtime.py
（由 05_internals.py 按顺序调用；也可单独运行）

演示：
  ④ sys.intern：字符串驻留，is 比较 vs == 比较
  ⑤ sys.is_finalizing：解释器是否正在关闭
  ⑥ sys.exc_info：在 except 块里获取当前异常三元组
"""
import sys


def demo04_intern():
    """④ sys.intern：字符串驻留，is 比较 vs == 比较"""
    print("④ sys.intern —— 字符串驻留")

    # CPython 会自动驻留：纯字母/数字/下划线的短字符串、编译期确定的常量
    a = "hello"
    b = "hello"
    print("  'hello' is 'hello':", a is b,
          "（CPython 编译期常量折叠，通常自动驻留，但不保证）")

    # 含空格的字符串不会被自动驻留
    s1 = "hello world"
    s2 = "hello world"
    print("  'hello world' 自动 is:", s1 is s2,
          "（含空格，CPython 可能不自动驻留）")

    # 手动驻留，保证 is 为 True
    i1 = sys.intern("hello world")
    i2 = sys.intern("hello world")
    print("  手动 intern 后 is:", i1 is i2, "（保证 True）")
    print("  手动 intern 后 ==:", i1 == i2, "（值相同）")

    print()
    print("  适用场景:")
    print("    大量重复字符串（CSV 列名、状态码字符串）驻留后节省内存")
    print("    dict/set 查找时，驻留字符串的 is 比较（O(1)）比 == 更快")
    print("    注意: Python 3.12+ 的 dict key 查找已高度优化，普通代码无需手动 intern")


def demo05_is_finalizing():
    """⑤ sys.is_finalizing：解释器是否正在关闭"""
    print("⑤ sys.is_finalizing —— 检测解释器关闭阶段")
    print("  当前调用结果:", sys.is_finalizing(), "（正常运行中，预期 False）")
    print()

    class ResourceWatcher:
        """演示在 __del__ 里安全使用 sys 的方式"""

        def __del__(self):
            # 解释器关闭时，全局变量可能已被置为 None
            # 必须先判断 sys 是否还存在
            if sys is None:
                return
            if sys.is_finalizing():
                # 正在关闭：不要访问其他模块（可能已被回收）
                return
            # 正常析构：可以安全访问其他资源
            pass  # 此处可放清理代码

    w = ResourceWatcher()
    del w   # 触发 __del__，此时 is_finalizing() 为 False，安全
    print("  ResourceWatcher 正常析构完毕")
    print()
    print("  注意事项:")
    print("    解释器退出时（atexit 之后），全局变量逐一被设为 None")
    print("    此时 __del__ 可能被调用，sys 本身也可能为 None")
    print("    安全写法: if sys and not sys.is_finalizing(): ...")


def demo06_exc_info():
    """⑥ sys.exc_info：在 except 块里获取当前异常三元组"""
    print("⑥ sys.exc_info —— 当前异常信息")

    # except 块外调用返回三个 None
    outside = sys.exc_info()
    print("  except 块外调用:", outside)

    print()
    try:
        result = 1 / 0
    except ZeroDivisionError:
        exc_type, exc_value, exc_tb = sys.exc_info()
        print("  在 except ZeroDivisionError 内:")
        print("    exc_type:", exc_type)
        print("    exc_value:", exc_value)
        print("    exc_tb:", exc_tb, type(exc_tb))

    # 离开 except 块后，exc_info 重置
    after = sys.exc_info()
    print("  离开 except 后:", after)

    print()
    # 嵌套异常时 exc_info 的变化
    try:
        try:
            raise ValueError("内层错误")
        except ValueError:
            inner_info = sys.exc_info()
            print("  内层 except 中 exc_info:", inner_info[0], inner_info[1])
            raise RuntimeError("外层错误")
    except RuntimeError:
        outer_info = sys.exc_info()
        print("  外层 except 中 exc_info:", outer_info[0], outer_info[1])

    print()
    print("  Python 3.11+ 推荐: except Exception as e: 直接使用 e")
    print("  sys.exc_info() 主要用于需要三元组参数的旧式 API，如 logging.exception()")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo04_intern()
    print()
    demo05_is_finalizing()
    print()
    demo06_exc_info()


if __name__ == "__main__":
    main()
