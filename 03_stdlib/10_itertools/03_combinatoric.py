"""itertools 组合数学工具 —— product / permutations / combinations

Python 3.12。
运行: python 03_combinatoric.py

组合数学工具都是惰性生成器，按字典序输出，不产生中间 list。

演示：
  ① product：笛卡尔积（嵌套 for 循环的惰性等价）
  ② product(repeat=n)：自笛卡尔积
  ③ permutations：全排列（有序，无重复取）
  ④ combinations：组合（无序，无重复取）
  ⑤ combinations_with_replacement：允许重复取的组合
  ⑥ 实际场景：测试用例参数矩阵
  ⑦ 实际场景：密码暴力枚举（演示用，受限字符集）

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-② combinatoric_product.py
  ③-⑤ combinatoric_selection.py
  ⑥-⑦ combinatoric_scenarios.py
"""
import combinatoric_product
import combinatoric_selection
import combinatoric_scenarios


if __name__ == "__main__":
    combinatoric_product.main()
    combinatoric_selection.main()
    combinatoric_scenarios.main()
