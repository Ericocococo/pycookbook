"""subprocess —— subprocess.run 全面用法

标准库。Python 3.12。
运行: python 01_run.py

subprocess.run 是启动子进程的首选 API（Python 3.5+）：
它等待子进程结束后返回 CompletedProcess 对象。

演示：
  ① 基础调用：list 参数 vs string 参数，以及为什么推荐 list
  ② CompletedProcess：returncode / stdout / stderr 字段
  ③ capture_output + text：捕获并解码输出（最常用组合）
  ④ check=True：非零退出码自动抛 CalledProcessError
  ⑤ cwd / env：指定工作目录和环境变量
  ⑥ timeout：设置超时，超时抛 TimeoutExpired

学习阶段：
  ①–④ 基础调用 / CompletedProcess / 捕获输出 / check → subprocess_run.py
  ⑤–⑥ cwd & env / timeout → subprocess_options.py
"""
import subprocess_run
import subprocess_options


if __name__ == "__main__":
    subprocess_run.main()
    print()
    subprocess_options.main()
