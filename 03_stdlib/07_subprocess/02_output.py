"""subprocess —— 输出控制：PIPE / DEVNULL / stderr / 实时读取

标准库。Python 3.12。
运行: python 02_output.py

核心问题：子进程输出去哪？
  - 默认：继承父进程终端，直接打到屏幕（父进程拿不到）
  - PIPE：通过内存管道，父进程捕获成字符串
  - DEVNULL：丢弃（静音，类似重定向到 /dev/null）

演示：
  ① PIPE vs DEVNULL vs 默认（不捕获）
  ② stderr 三种策略：分别捕获 / 合并 / 静默
  ③ encoding / errors：精确控制字节解码
  ④ 实时逐行读取：Popen + stdout 迭代

学习阶段：
  ①–② 输出目的地 / stderr 策略 → subprocess_output.py
  ③–④ encoding & errors / 实时逐行读取 → subprocess_stream.py
"""
import subprocess_output
import subprocess_stream


if __name__ == "__main__":
    subprocess_output.main()
    subprocess_stream.main()
