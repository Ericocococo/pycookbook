"""subprocess —— 进阶：超时清理 / 后台进程 / 注入陷阱 / 无窗口 / asyncio

标准库。Python 3.12。
运行: python 05_advanced.py

演示：
  ① 超时后完整清理流程（kill + communicate）
  ② 后台进程：fire-and-forget，不阻塞父进程
  ③ shell 注入陷阱：为什么用户输入不能直接拼进命令
  ④ Windows 无窗口运行（CREATE_NO_WINDOW）
  ⑤ asyncio 异步子进程：在 async 程序里并发启动多进程

学习阶段：
  ①–③ 超时清理 / 后台进程 / shell 注入陷阱 → advanced_lifecycle.py
  ④–⑤ Windows 无窗口运行 / asyncio 异步子进程 → advanced_windows_async.py
"""
import advanced_lifecycle
import advanced_windows_async


if __name__ == "__main__":
    advanced_lifecycle.main()
    advanced_windows_async.main()
