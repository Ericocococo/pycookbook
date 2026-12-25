"""lambda 阶段 2 —— 不适用场景与循环陷阱

Python 3.12。
运行: python lambda_pitfalls.py
（由 02_lambda.py 按顺序调用；也可单独运行）

演示：
  ④ 不适用：复杂逻辑用 def 更清晰
  ⑤ 经典陷阱：lambda 捕获变量（循环里的坑）
"""


# ---------------------------------------------------------------------------
# ④ 不适用：复杂逻辑
# ---------------------------------------------------------------------------

def demo04_when_not_to_use():
    """④ lambda 不适合复杂逻辑——用 def 更清晰"""
    print("\n④ 不适用场景")

    # 反例：把复杂逻辑塞进 lambda（可读性极差）
    bad = lambda x: "正数" if x > 0 else ("负数" if x < 0 else "零")
    # 应该写成 def
    def classify(x: int) -> str:
        """分类数字符号"""
        if x > 0:
            return "正数"
        elif x < 0:
            return "负数"
        return "零"

    for n in [-3, 0, 5]:
        print(f"  classify({n:2d}) = {classify(n)}")

    # 反例：lambda 赋值给变量（PEP8 要求用 def）
    # bad_style = lambda x: x * 2   # linter 会警告
    # 正确：
    def double(x): return x * 2
    print(f"  double(7) = {double(7)}")


# ---------------------------------------------------------------------------
# ⑤ 经典陷阱：循环里的 lambda
# ---------------------------------------------------------------------------

def demo05_loop_trap():
    """⑤ 经典陷阱：lambda 捕获的是变量名，不是当前值"""
    print("\n⑤ 循环陷阱")

    # 错误写法：所有 lambda 捕获同一个变量 i
    funcs_bad = [lambda x: x + i for i in range(5)]
    # 循环结束后 i=4，所有 lambda 都用 i=4
    print(f"  坏写法 funcs_bad[0](10) = {funcs_bad[0](10)}")   # 期望 10，实际 14
    print(f"  坏写法 funcs_bad[3](10) = {funcs_bad[3](10)}")   # 期望 13，实际 14

    # 正确写法 A：默认参数捕获当前值（最常用）
    funcs_good_a = [lambda x, i=i: x + i for i in range(5)]
    print(f"  好写法A funcs_good_a[0](10) = {funcs_good_a[0](10)}")  # 10
    print(f"  好写法A funcs_good_a[3](10) = {funcs_good_a[3](10)}")  # 13

    # 正确写法 B：用工厂函数（闭包），在 03_closure.py 里有详细说明
    def make_adder(n):
        return lambda x: x + n

    funcs_good_b = [make_adder(i) for i in range(5)]
    print(f"  好写法B funcs_good_b[0](10) = {funcs_good_b[0](10)}")  # 10
    print(f"  好写法B funcs_good_b[3](10) = {funcs_good_b[3](10)}")  # 13


def main():
    demo04_when_not_to_use()
    demo05_loop_trap()


if __name__ == "__main__":
    main()
