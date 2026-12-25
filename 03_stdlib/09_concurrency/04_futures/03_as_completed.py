"""concurrent.futures —— as_completed / wait / Future 进阶

标准库。Python 3.12。
运行: python 03_as_completed.py

演示：
  ① as_completed：哪个先完成先处理（不等全部完成）
  ② wait：等待指定条件（全部完成 / 任意完成 / 任意异常）
  ③ 超时处理
  ④ 取消 Future
  ⑤ 综合场景：带重试的并发任务

阶段模块（各自可单独运行，入口按原顺序调用）：
  ①-③ as_completed_basics.py（提供 fetch / fetch_with_error）
  ④-⑤ future_control.py
"""
import as_completed_basics
import future_control


if __name__ == "__main__":
    as_completed_basics.main()
    future_control.main()
