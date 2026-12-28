"""sys 标准流 —— stdout / stderr 零基础示例

标准库。Python 3.12。
运行: python streams_basic.py
（由 03_io.py 按顺序调用；也可单独运行）

三个标准流（Python 把操作系统提供的输入/输出通道包装成文件对象）：
  sys.stdin   标准输入，文件描述符 0，程序读取输入的默认来源
  sys.stdout  标准输出，文件描述符 1，print() 默认写到这里，放正常结果
  sys.stderr  标准错误，文件描述符 2，放错误 / 警告 / 诊断信息

默认情况下 stdout 和 stderr 都显示在终端，但它们是两条独立通道：
  python streams_basic.py > out.txt        # 只重定向 stdout，stderr 仍显示在终端
  python streams_basic.py 2> err.txt       # 只重定向 stderr
  python streams_basic.py > out.txt 2>&1   # stderr 合并进 stdout 一起写入 out.txt
"""
import sys


def demo01_two_streams():
    """① 正常输出写 stdout，错误提示写 stderr"""
    print("① stdout：这是一条正常结果")
    # print 的 file 参数指定输出目标；默认是 sys.stdout，这里显式改成 sys.stderr
    print("① stderr：这是一条错误提示", file=sys.stderr)


def demo02_write_methods():
    """② 直接调用流对象的 write()；write 不会自动换行"""
    sys.stdout.write("② stdout.write：不自动换行，需要自己写 \\n\n")
    sys.stderr.write("② stderr.write：写入标准错误\n")


def demo03_fileno():
    """③ 文件描述符：0=stdin，1=stdout，2=stderr"""
    print("③ 标准流的文件描述符（fileno）：")
    print(f"  sys.stdin.fileno()  = {sys.stdin.fileno()}   # 0 标准输入")
    print(f"  sys.stdout.fileno() = {sys.stdout.fileno()}   # 1 标准输出")
    print(f"  sys.stderr.fileno() = {sys.stderr.fileno()}   # 2 标准错误")


def demo04_two_channels():
    """④ 两条通道独立：可以分别重定向，互不影响"""
    print("④ 正常结果 -> stdout")
    print("④ 诊断信息 -> stderr", file=sys.stderr)
    # 注意：终端里两行谁先出现取决于 stdout / stderr 各自的缓冲与调度
    print("   用 `python streams_basic.py > out.txt 2> err.txt` 可分别保存两条通道")


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_two_streams()
    print()
    demo02_write_methods()
    print()
    demo03_fileno()
    print()
    demo04_two_channels()


if __name__ == "__main__":
    main()
