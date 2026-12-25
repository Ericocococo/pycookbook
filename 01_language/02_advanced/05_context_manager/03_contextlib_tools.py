"""contextlib 工具 + 异步上下文管理器

Python 3.12。
运行: python 03_contextlib_tools.py

contextlib 提供了一组辅助工具，让"资源管理"更灵活：
  suppress       —— 静默指定异常
  ExitStack      —— 动态注册任意数量的上下文管理器
  nullcontext    —— 条件性 with 时的占位符
  closing        —— 把任意有 close() 的对象包装成 CM
  asynccontextmanager —— @contextmanager 的异步版
  AbstractContextManager / AbstractAsyncContextManager —— 基类

演示：
  ① suppress：静默指定异常
  ② ExitStack：动态注册多个 CM
  ③ ExitStack 作为资源组 + 回调
  ④ nullcontext：条件性 with
  ⑤ closing：包装只有 close() 的对象
  ⑥ async with + @asynccontextmanager

阶段模块：
  contextlib_sync.py    → ①②③
  contextlib_helpers.py → ④⑤
  contextlib_async.py   → ⑥
"""

import contextlib_sync
import contextlib_helpers
import contextlib_async


if __name__ == "__main__":
    contextlib_sync.main()
    contextlib_helpers.main()
    contextlib_async.main()
