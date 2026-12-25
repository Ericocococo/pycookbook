# FastAPI clients —— requests 请求脚本

[上级 README](../README.md) 配套的 requests 客户端目录：先启动对应 FastAPI 服务，再用脚本逐条调用接口，相当于 Python 版 curl。

| 文件 | 演示内容 |
|------|----------|
| [01_hello.py](01_hello.py) | 最小应用：GET `/` 纯文本与 GET `/json` JSON，服务端口 8021 |
| [02_routing.py](02_routing.py) | 路径参数、404、查询参数与 POST/PUT/DELETE，服务端口 8022 |
| [03_request_response.py](03_request_response.py) | JSON body、Header、自定义状态码与响应头，服务端口 8023 |
| [04_pydantic_depends.py](04_pydantic_depends.py) | Pydantic 校验与 Depends token 鉴权，服务端口 8024 |
| [05_response_model.py](05_response_model.py) | 响应模型过滤 password 字段，服务端口 8025 |
| [06_form_cookie.py](06_form_cookie.py) | 表单登录、Cookie 读写与 401 响应，服务端口 8026 |
| [07_exception_handler.py](07_exception_handler.py) | 正常下单、库存不足与 422 校验失败的统一错误格式，服务端口 8027 |
| [08_router_structure.py](08_router_structure.py) | APIRouter 拆分路由与 prefix 前缀，服务端口 8028 |
| [09_middleware.py](09_middleware.py) | CORS 跨域与请求计时中间件响应头，服务端口 8029 |
| [10_file.py](10_file.py) | 文件上传、文件列表查询与下载，服务端口 8030 |
| [12_database.py](12_database.py) | SQLAlchemy 内存库用户增删改查，服务端口 8032 |
| [13_background_task.py](13_background_task.py) | 注册接口触发后台任务，随后查询任务列表，服务端口 8033 |
| [14_auth.py](14_auth.py) | 注册、登录取 token 与受保护 `/me` 接口，服务端口 8034 |
| [15_lifespan.py](15_lifespan.py) | 应用 lifespan 启动与关闭生命周期相关接口，服务端口 8035 |
| [16_websocket.py](16_websocket.py) | WebSocket 连接后收发消息，服务端口 8036 |
| [_utils.py](_utils.py) | 公共请求函数 `get`/`post`/`put`/`delete`，内部辅助，不单独运行 |

## 运行

在仓库根目录进入 FastAPI 目录，先起服务再用客户端测试（Git Bash）：

```bash
cd 07_backend/01_web/02_fastapi
python 01_hello.py --serve      # 终端 1：启动对应配方服务，以 01 为例（端口 8021）
python clients/01_hello.py      # 另开终端：运行对应客户端，如 clients/02_routing.py
```

- 依赖：基础为 `pip install fastapi "uvicorn[standard]" requests`。<br>[06_form_cookie.py](../06_form_cookie.py) 与 [10_file.py](../10_file.py) 另需 `python-multipart`。<br>[12_database.py](../12_database.py) 另需 `sqlalchemy`。<br>[14_auth.py](../14_auth.py) 另需 `pyjwt passlib[bcrypt]`。<br>[16_websocket.py](../16_websocket.py) 另需 `websockets`。
- 上级目录的 [11_testing.py](../11_testing.py) 与 [17_deploy.py](../17_deploy.py) 没有对应客户端。未启动服务时客户端会提示「连接失败，请先启动服务」。
