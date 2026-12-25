"""字符串 —— 索引与切片

Python 3.12。
运行: python 04_slice.py

演示：
  ① 正索引与负索引
  ② 基础切片：[start:stop]
  ③ 步长：[start:stop:step]
  ④ 常用切片技巧：反转 / 隔位 / 去头去尾
  ⑤ 字符串不可变：切片返回新字符串

学习阶段：
  ①–③ 索引 / 基础切片 / 步长 → slice_basics.py
  ④–⑤ 常用技巧 / 不可变特性 → slice_usage.py
"""
import slice_basics
import slice_usage


if __name__ == "__main__":
    slice_basics.main()
    slice_usage.main()
