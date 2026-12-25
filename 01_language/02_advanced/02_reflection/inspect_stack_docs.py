"""反射 —— inspect 模块（调用栈与自动文档）：currentframe / stack / 自动生成帮助

标准库。Python 3.12。运行: python inspect_stack_docs.py
入口 04_inspect.py 按原顺序调用本模块 main()。
示例类/函数 Circle / greet 定义在 inspect_members.py。

演示：
  ⑤ currentframe() / stack()：调用栈自省
  ⑥ 综合场景：自动生成函数的帮助文档
"""
import inspect

from inspect_members import Circle, greet


# ---------------------------------------------------------------------------
# ⑤ 调用栈自省
# ---------------------------------------------------------------------------

def demo05_stack():
    """⑤ currentframe() / stack()：调用栈

    inspect.currentframe()  返回当前帧对象（FrameInfo 的基础）
    inspect.stack()         返回从当前帧到最顶层的调用栈列表

    每个 FrameInfo 包含：
      frame           帧对象（包含局部变量、全局变量）
      filename        源文件路径
      lineno          当前行号
      function        函数名
      code_context    源码行（列表）

    用途：日志记录当前调用位置、调试工具、测试断言框架。
    """
    print("\n⑤ 调用栈")

    def get_caller_info(depth=1):
        """返回调用者的函数名和行号"""
        frame_info = inspect.stack()[depth]
        return f"{frame_info.function}:{frame_info.lineno}"

    def level_a():
        return get_caller_info(depth=1)   # 谁调用了 get_caller_info

    def level_b():
        return level_a()

    print("  调用者:", level_b())

    # 打印当前调用栈（简化）
    stack = inspect.stack()
    print("  当前调用栈（前 4 帧）:")
    for fi in stack[:4]:
        print(f"    {fi.function}() in {fi.filename.split('/')[-1].split(chr(92))[-1]}:{fi.lineno}")


# ---------------------------------------------------------------------------
# ⑥ 综合场景：自动生成帮助文档
# ---------------------------------------------------------------------------

def demo06_auto_doc():
    """⑥ 综合场景：自动生成函数帮助摘要

    框架通常用 inspect 自动提取函数信息生成 API 文档或 CLI 帮助。
    """
    print("\n⑥ 自动生成帮助摘要")

    def describe(func):
        """提取函数的签名 + 文档字符串摘要"""
        sig = inspect.signature(func)
        doc = inspect.getdoc(func) or "（无文档）"   # getdoc 会自动去除缩进

        lines = [f"  函数: {func.__name__}{sig}"]
        lines.append(f"  说明: {doc.splitlines()[0]}")
        lines.append("  参数:")
        for name, param in sig.parameters.items():
            ann = "" if param.annotation is inspect.Parameter.empty else f": {param.annotation.__name__ if hasattr(param.annotation, '__name__') else param.annotation}"
            default = "" if param.default is inspect.Parameter.empty else f" = {param.default!r}"
            lines.append(f"    {name}{ann}{default}  [{param.kind.name}]")
        return "\n".join(lines)

    print(describe(greet))
    print()
    print(describe(Circle.__init__))


def main():
    demo05_stack()
    demo06_auto_doc()


if __name__ == "__main__":
    main()
