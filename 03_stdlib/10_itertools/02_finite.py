"""itertools 有限迭代器 —— chain / takewhile / dropwhile / zip_longest / accumulate 等

Python 3.12。
运行: python 02_finite.py

有限迭代器：以输入数据为界，总会终止。

演示：
  ① chain：串联多个迭代器
  ② chain.from_iterable：从可迭代对象的可迭代对象串联
  ③ takewhile / dropwhile：按谓词截取/跳过前缀
  ④ zip_longest：以最长者为准
  ⑤ compress：按掩码过滤
  ⑥ starmap：解包参数的 map
  ⑦ accumulate：累积中间值
  ⑧ groupby：按键分组（需先排序）
  ⑨ pairwise：相邻元素对（Python 3.10+）
  ⑩ 实际场景：日志分析管道

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-④ finite_chain_zip.py
  ⑤-⑦ finite_compress_accumulate.py
  ⑧-⑩ finite_groupby_pipeline.py
"""
import finite_chain_zip
import finite_compress_accumulate
import finite_groupby_pipeline


if __name__ == "__main__":
    finite_chain_zip.main()
    finite_compress_accumulate.main()
    finite_groupby_pipeline.main()
