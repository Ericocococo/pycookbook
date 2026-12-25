"""subprocess —— 管道链：Python 原生替代 shell 管道

标准库。Python 3.12。
运行: python 04_pipe.py

shell 管道：cmd1 | cmd2
  cmd1 的 stdout 直接连到 cmd2 的 stdin，操作系统负责传输。

Python 原生管道：p1.stdout → p2.stdin
  父进程把 p1 的 PIPE stdout 接到 p2 的 stdin，
  比 shell=True 更安全、可移植、每个进程 returncode 都可以单独检查。

演示：
  ① 两进程管道（基础：producer | consumer）
  ② 三进程管道链（producer | filter | reducer）
  ③ 死锁陷阱与 communicate 安全写法
  ④ shell=True 管道对比（简单但有风险）

学习阶段：
  ①–③ 两进程 / 三进程 / 死锁安全写法 → pipe_chain.py
  ④ shell=True vs Python 原生管道 → pipe_shell.py

当前入口仅启用 ④（其余阶段默认注释，可按需取消注释或单独运行模块）。
"""
import pipe_chain
import pipe_shell


if __name__ == "__main__":
    # 其余阶段默认注释，需要时取消注释：
    # pipe_chain.main()
    pipe_shell.main()
