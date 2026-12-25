# 07_backend —— 后端工程

后端开发相关内容，当前包含 Web 后端入门与常见框架。

## 内容

| 目录 | 内容 |
|---|---|
| [01_web/](01_web/README.md) | 原生 `http.server` 入门 + Flask / FastAPI / Tornado / Sanic 四个 Web 框架横向对比与配方 |

## 常用操作

```bash
# 先看标准库原生 http.server
python 07_backend/01_web/00_stdlib_http/01_hello.py

# 再看框架（需先安装对应依赖）
python 07_backend/01_web/01_flask/01_hello.py
```

## 注意事项

- 各框架配方需要先安装对应第三方库（见各目录 README）；本机 quant311 已装 Tornado，Flask / FastAPI / Sanic 未安装。
- 原生 `http.server` 仅用于教学和基础场景，不直接用于生产。
