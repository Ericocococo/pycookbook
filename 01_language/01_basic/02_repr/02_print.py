"""对象表示 —— print 完整用法

Python 3.12。
运行: python 02_print.py

print(*objects, sep=' ', end='\n', file=sys.stdout, flush=False)

大多数人只用 print(x)，但四个参数各有用处。

演示：
  ① sep：多个参数之间的分隔符
  ② end：结尾字符（默认换行）
  ③ file：输出到文件或 stderr
  ④ flush：立即刷新缓冲区
  ⑤ 实际场景：进度条 / 打印到文件 / 打印到 stderr

学习阶段：
  ①–③ sep / end / file → print_params.py
  ④–⑤ flush / 实际场景 → print_flush.py
"""
import print_params
import print_flush


if __name__ == "__main__":
    print_params.main()
    print_flush.main()
