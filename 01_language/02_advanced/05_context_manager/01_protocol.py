"""上下文管理器协议 —— __enter__ / __exit__

Python 3.12。
运行: python 01_protocol.py

with 语句保证"进入时初始化，离开时清理"——无论是否抛异常。
实现协议只需两个方法：
  __enter__(self)                   → 返回值绑定到 as 变量
  __exit__(self, exc_type, exc_val, tb) → 返回 True 抑制异常，False 让异常传播

演示：
  ① with 语句等价展开（手动调用 __enter__ / __exit__）
  ② 最简上下文管理器：文件包装器
  ③ __exit__ 的三个参数：处理异常
  ④ 抑制指定异常（return True）
  ⑤ 嵌套 with 与多变量 with
  ⑥ 实际场景：数据库事务管理器

阶段模块：
  protocol_basics.py     → ①②
  protocol_exceptions.py → ③④
  protocol_patterns.py   → ⑤⑥
"""

import protocol_basics
import protocol_exceptions
import protocol_patterns


if __name__ == "__main__":
    protocol_basics.main()
    protocol_exceptions.main()
    protocol_patterns.main()
