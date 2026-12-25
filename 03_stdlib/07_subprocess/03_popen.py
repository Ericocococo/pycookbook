"""subprocess —— Popen：精细控制子进程生命周期

标准库。Python 3.12。
运行: python 03_popen.py

Popen 是 subprocess 的底层 API，run() 内部就是调用它实现的。
需要以下场景时直接用 Popen：
  - 实时读取子进程输出（不等结束）
  - 向子进程发送数据（stdin 交互）
  - 非阻塞轮询进程状态
  - 更精细的生命周期控制（如超时后 kill 再清理）

演示：
  ① with 语句管理 Popen 生命周期（自动 wait + 关闭管道）
  ② communicate()：一次性收发，内置防死锁
  ③ stdin 管道：向子进程发送数据
  ④ poll()：非阻塞检查进程是否结束
  ⑤ wait()：阻塞等待，以及为什么要配合 communicate 而非直接 wait+read

学习阶段：
  ①–③-补 with / communicate / stdin / 多行 stdin → popen_io.py
  ④–⑤ poll / wait → popen_state.py
"""
import popen_io
import popen_state


if __name__ == "__main__":
    popen_io.main()
    popen_state.main()
