"""sys 标准流与编码 —— stdin / stdout / stderr 属性查询

标准库。Python 3.12。
运行: python io_streams.py
（由 03_io.py 按顺序调用；也可单独运行）

标准流：stdin = 标准输入、stdout = 标准输出（正常结果）、stderr = 标准错误（错误/诊断），
默认都显示在终端，但 stdout 与 stderr 是两条独立通道。

演示：
  ① sys.stdin / sys.stdout / sys.stderr：类型、fileno、encoding、line_buffering
  ② sys.__stdout__ / sys.__stdin__：原始流引用（重定向后恢复用）
  ③ sys.getdefaultencoding() / sys.getfilesystemencoding() / sys.getwindowsversion()
"""
import sys


def demo01_streams():
    """① sys.stdin / sys.stdout / sys.stderr：类型、fileno、encoding、line_buffering"""
    print("① 标准流属性一览")
    # stdin 在非交互模式下也存在，但演示时避免实际读取
    # stdout 放正常输出，stderr 放错误/诊断；两者是独立通道，默认都输出到终端
    for name, stream in [("stdout", sys.stdout), ("stderr", sys.stderr)]:
        print(f"  sys.{name}:")
        print("    type:", type(stream))
        print("    fileno():", stream.fileno())            # 0=stdin, 1=stdout, 2=stderr
        print("    encoding:", stream.encoding)
        print("    line_buffering:", stream.line_buffering) # True 时每行末尾自动 flush
        print("    errors:", stream.errors)                  # 编码错误处理策略

    print("  sys.stdin 类型:", type(sys.stdin))
    print("  sys.stdin fileno():", sys.stdin.fileno())       # 文件描述符 0


def demo02_original_streams():
    """② sys.__stdout__ / sys.__stdin__：原始流引用（重定向后恢复用）"""
    print("② 原始流引用")
    print("  sys.__stdout__ is sys.stdout:", sys.__stdout__ is sys.stdout)
    print("  sys.__stdin__  is sys.stdin:", sys.__stdin__ is sys.stdin)
    print("  sys.__stderr__ is sys.stderr:", sys.__stderr__ is sys.stderr)
    print()
    print("  用途: 重定向 sys.stdout 后，sys.__stdout__ 始终指向真实终端")
    print("    恢复写法: sys.stdout = sys.__stdout__")
    print("    优于直接赋值的地方: 无需事先保存，随时可取原始流")


def demo03_encoding():
    """③ sys.getdefaultencoding() / sys.getfilesystemencoding() / sys.getwindowsversion()"""
    print("③ 编码查询")
    print("  sys.getdefaultencoding():", sys.getdefaultencoding())        # 通常 'utf-8'
    print("  sys.getfilesystemencoding():", sys.getfilesystemencoding())  # 文件名编码
    print()
    print("  区别:")
    print("    getdefaultencoding() — str.encode() 默认编码，Python 3 固定 utf-8")
    print("    getfilesystemencoding() — 文件路径与操作系统交互时用的编码")
    print("      Windows: 'utf-8'（Python 3.6+ 默认）/ 旧版可能 'mbcs'")
    print("      Linux/macOS: 通常 'utf-8'")
    print()
    if hasattr(sys, "getwindowsversion"):
        wv = sys.getwindowsversion()
        print("  sys.getwindowsversion():", wv)
        print("    major:", wv.major, "  minor:", wv.minor, "  build:", wv.build)
        print("    service_pack:", wv.service_pack)
    else:
        print("  sys.getwindowsversion(): 仅 Windows 可用（当前非 Windows）")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_streams()
    print()
    demo02_original_streams()
    print()
    demo03_encoding()


if __name__ == "__main__":
    main()
