"""sys —— 标准流与编码

标准库。Python 3.12。运行: python 03_io.py

学习阶段：
  ①–③ 标准流属性 / 原始流引用 / 编码查询 → io_streams.py
  ④–⑦ 重定向 / write vs print / flush / stream 参数 → io_output.py
"""
import io_streams
import io_output


if __name__ == "__main__":
    io_streams.main()
    print()
    io_output.main()
