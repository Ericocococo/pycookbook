"""对象表示 —— id / hash / is vs ==

Python 3.12。
运行: python 04_id_hash.py

演示：
  ① id()：对象的唯一标识（内存地址）
  ② is vs ==：身份比较 vs 值比较
  ③ hash()：哈希值，决定对象能否放进 set/dict
  ④ __hash__ / __eq__：自定义哈希和相等
  ⑤ 小整数缓存和字符串驻留：is 的陷阱

学习阶段：
  ①–③ id / is vs == / hash → id_hash_basics.py
  ④–⑤ 自定义 __hash__ / 小整数缓存与驻留 → id_hash_custom_intern.py
"""
import id_hash_basics
import id_hash_custom_intern


if __name__ == "__main__":
    id_hash_basics.main()
    id_hash_custom_intern.main()
