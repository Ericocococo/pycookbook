"""生成器表达式 —— (x for x in ...) vs 列表推导式

Python 3.12。
运行: python 03_generator_expr.py

生成器表达式：把列表推导式的 [] 换成 ()，得到惰性迭代器而非列表。
语法上与列表推导式完全对称；区别只在内存和时机。

演示：
  ① 语法对比：列表推导式 vs 生成器表达式
  ② 内存对比：不产生中间列表
  ③ 惰性求值：值在需要时才计算
  ④ 链式组合：多个生成器表达式串联
  ⑤ 配合内置函数：sum / any / all / max / min
  ⑥ 注意：生成器表达式只能遍历一次
"""

# 阶段模块：①②③ 在 genexpr_basics.py，④⑤⑥ 在 genexpr_advanced.py
import genexpr_basics
import genexpr_advanced


if __name__ == "__main__":
    genexpr_basics.main()
    genexpr_advanced.main()
