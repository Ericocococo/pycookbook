# Python Cookbook 结构与约定

> 一个存放 Python 语法与实战代码的仓库:目录结构设计,以及写作、命名与协作约定。
> 核心原则:**顶层按"知识的性质"分,桶少而稳定;领域无限增长时往对应大区里加子目录,永远有明确落位。**
> 约定:**所有层级目录统一带两位序号前缀(`01_ 02_ ...`),阅读顺序即学习/工程顺序。**

---

## 设计哲学

- **上半区(01–06,"Python 怎么用")**:`language / algorithms / stdlib / libraries / extending` 大多稳定、几乎不增长;
  唯 `05_frameworks`(开源应用框架 vnpy/godzilla…)是例外 —— 它随所研究的项目增长、依赖偏重,只是序号恰好排在此处。
- **下半区(07–11,"用 Python 做什么")**(无限增长):`backend / data / ai / ops / projects`
- 新东西来了,先问它属于哪个大区,再往里加子目录 —— 不会再出现"万能垃圾桶"。
- **不设计静态清单,而是设计生长规则。**
- **序号只表示顺序,不表示优先级**;插入新目录时就近取号,必要时整体重排。

---

## 顶层结构

```
pycookbook/
│
├── 01_language/      # 语言本身      —— 有限、稳定、几乎不增长
├── 02_algorithms/    # 算法与模式    —— ★新增:数据结构/经典算法/设计模式
├── 03_stdlib/        # 标准库        —— 有限
├── 04_libraries/     # 通用三方库    —— 缓慢增长(http/pydantic/loguru...)
├── 05_frameworks/    # 开源应用框架  —— 领域平台/开源系统二开(vnpy/godzilla...)
├── 06_extending/     # 扩展/性能     —— pybind11/cython/numba
│
├── 07_backend/       # ★ 后端工程    —— 无限增长区①
├── 08_data/          # ★ 数据        —— 无限增长区②
├── 09_ai/            # ★ 人工智能    —— 无限增长区③(最大)
├── 10_ops/           # ★ 工程化      —— 无限增长区④
└── 11_projects/      # ★ 项目实战    —— 无限增长区⑤
```

---

## 完整目录树

```
pycookbook/                               # 顶层仓库(可运行的配方集)
│
├── README.md                             # 总索引:每个系列一句话导航
├── pyproject.toml                        # 依赖锁版本,一键装齐所有 demo 依赖
├── .python-version                       # 声明 Python 版本(如 3.12)
├── .gitignore                            # ★新增:忽略 __pycache__/.venv/*.egg-info 等
├── LICENSE                               # ★新增:开源许可证
├── CONTRIBUTING.md                       # ★新增:配方风格与提交约定
├── .github/workflows/                    # ★新增:CI(装依赖→跑测试→lint)
│
├── 01_language/                          # ═══ 语言本身(按难度递进)═══
│   ├── 01_basic/                         # 基础
│   │   ├── data_types.py                     # 数值/字符串/bool
│   │   ├── containers.py                     # list/dict/set/tuple
│   │   ├── control_flow.py                   # if/for/while/match
│   │   ├── functions.py                      # 参数/返回值/作用域
│   │   ├── comprehensions.py                 # 推导式
│   │   ├── string_format.py                  # f-string/format
│   │   └── file_io.py                        # open/with/pathlib
│   ├── 02_advanced/                      # 高级
│   │   ├── oop.py                            # 类/继承/多态/魔术方法
│   │   ├── decorators.py                     # 装饰器
│   │   ├── generators_iterators.py           # 生成器/迭代器
│   │   ├── context_managers.py               # 上下文管理器
│   │   ├── exceptions.py                     # 异常/链式/异常组
│   │   ├── modules_packages.py               # 模块/包/import 机制
│   │   └── typing_hints.py                   # 类型注解
│   └── 03_expert/                        # 进阶(元编程/底层)
│       ├── metaclass.py                      # 元类
│       ├── descriptors.py                    # 描述符
│       ├── concurrency.py                    # 线程/进程/GIL
│       ├── asyncio_demo.py                   # 协程/异步
│       ├── memory_gc.py                      # 引用计数/垃圾回收
│       └── gotchas.py                        # 反直觉陷阱集
│
├── 02_algorithms/                        # ═══ ★新增:算法与设计模式 ═══
│   ├── 01_data_structures/               # 链表/栈/队列/树/图/堆/并查集
│   ├── 02_classic/                       # 排序/查找/递归分治/dp/贪心/回溯
│   └── 03_patterns/                      # 设计模式:单例/工厂/观察者/策略...
│
├── 03_stdlib/                            # ═══ 常用标准库(查得最勤)═══
│   │                                     #   每个库一个子目录,内部按功能拆成多个带序号 .py;
│   │                                     #   紧密相关的小库可合并一个目录(如 json_pickle、os_sys_subprocess)
│   ├── 01_argparse/                      # 命令行解析: basic/types/actions/nargs/groups/...
│   ├── 02_pathlib/                       # Path 对象: 拼接/遍历/读写/文件系统操作
│   ├── 03_shutil/                        # 高级文件操作: 复制/移动/归档/磁盘信息
│   ├── 04_json/                          # JSON 序列化: dumps/loads/自定义编码/钩子
│   ├── 05_os/                            # OS 接口: 路径/目录/文件/环境变量/进程
│   ├── 06_sys/                           # 系统信息: 参数/路径/模块/IO 流
│   ├── 07_subprocess/                    # 子进程: run/Popen/管道/超时
│   ├── 08_importlib/                     # 动态导入: import_module/resource/metadata
│   ├── 09_concurrency/                   # 并发: threading/multiprocessing/queue
│   ├── 10_itertools/                     # 迭代器: count/cycle/chain/combinations/...
│   ├── 11_functools/                     # 高阶函数: lru_cache/partial/reduce/...
│   ├── 12_typing/                        # ★20260730 新增: 泛型/Protocol/TypedDict/Overload
│   ├── 13_asyncio/                       # ★20260730 新增: async/await/gather/run_in_executor
│   │
│   ├─ 规划（尚未建目录，用到时取下一序号）─
│   ├── NN_collections/                   # 规划: namedtuple/deque/Counter/defaultdict/ChainMap
│   ├── NN_datetime/                      # 规划: date/time/datetime/timedelta/时区/calendar
│   ├── NN_re/                            # 规划: 正则 match/search/findall/sub/分组/compile
│   ├── NN_logging/                       # 规划: logger/handler/formatter/级别/Filter
│   ├── NN_dataclasses/                   # 规划: @dataclass/field/post_init/__post_init__
│   ├── NN_enum/                          # 规划: Enum/IntEnum/StrEnum/auto/Flag
│   ├── NN_contextlib/                    # 规划: contextmanager/suppress/ExitStack/redirect_stdout
│   ├── NN_sqlite3/                       # 规划: 连接/游标/事务/参数化查询/row_factory
│   ├── NN_hashlib_secrets/               # 规划: md5/sha256/安全随机/token
│   ├── NN_concurrent_futures/            # 规划: ThreadPoolExecutor/ProcessPoolExecutor/Future
│   ├── NN_math_random_stats/             # 规划: sqrt/log/trig + random/shuffle/choices + mean/stdev/median
│   ├── NN_csv_pickle/                    # 规划: csv 读写/DictReader/Pandas 互转 + pickle 序列化
│   ├── NN_string_textwrap/               # 规划: 字符串常量/Formatter/textwrap/pprint
│   ├── NN_gzip_tarfile/                  # 规划: gzip/gz/bz2 压缩 + tarfile/zipfile 归档
│   ├── NN_urllib/                        # 规划: request/urlopen/parse/urlerror
│   ├── NN_uuid/                          # 规划: uuid1/uuid4/uuid5/转字符串
│   ├── NN_traceback_atexit/              # 规划: format_exc/print_exc + atexit 退出清理
│   └── NN_copy_warnings/                 # 规划: copy/deepcopy + warnings 控制
│
├── 04_libraries/                         # ═══ 通用三方库(跨领域高频)═══
│   ├── 01_http/                              # requests/httpx/aiohttp
│   ├── 02_data_validation/                   # pydantic v2/marshmallow/attrs
│   ├── 03_serialization/                     # orjson/msgpack/protobuf(protobuf 主位;RPC 用法见 07_backend/06_rpc)
│   ├── 04_cli_tools/                         # click/typer/rich
│   ├── 05_config_log/                        # dotenv/dynaconf/loguru/structlog
│   ├── 06_datetime_util/                     # arrow/pendulum
│   ├── 07_retry_schedule/                    # tenacity/apscheduler(库用法主位;任务队列见 07_backend/09)
│   ├── 08_file_parse/                        # openpyxl/pyyaml/pillow/python-docx
│   ├── 09_crypto_auth/                       # pyjwt/passlib/cryptography(jwt 库主位;鉴权流程见 07_backend/08)
│   ├── 10_performance/                       # cachetools/line_profiler/memory_profiler
│   ├── 11_template/                      # ★新增:jinja2/mako 模板引擎
│   ├── 12_async_tools/                   # ★新增:anyio/trio 异步生态
│   └── 13_email_msg/                     # ★新增:email/smtplib/imap 收发信
│
├── 05_frameworks/                        # ═══ 开源应用框架(领域平台,在其之上二次开发)═══
│   │                                     #   ★重定义:这里不是通用 web 框架 —— fastapi/django/
│   │                                     #   flask 已迁到 07_backend/01_web/;sqlalchemy→database、
│   │                                     #   scrapy→08_data/04_spider、pydantic→04_libraries。
│   │                                     #   本区专放 vnpy/godzilla 这类完整的领域级开源系统:
│   │                                     #   学它的架构、怎么用、怎么二次开发。
│   │                                     #   组织:领域 → 具体框架 → 架构笔记/使用/二开示例
│   └── 01_quant/                         # 量化交易
│       ├── 01_vnpy/                          # vnpy 量化交易系统框架(架构/策略开发/回测/二开)
│       └── 02_godzilla/                      # godzilla-community 量化框架(待调研)
│                                         #   其他领域/框架用到再按 NN_领域/NN_框架 追加
│
├── 06_extending/                         # ═══ 扩展 Python / 高性能 / 跨语言 ═══
│   ├── 01_ffi/                               # 调现成 C 库
│   │   ├── 01_ctypes/                            # ctypes
│   │   └── 02_cffi/                              # cffi
│   ├── 02_native_ext/                        # 写扩展模块
│   │   ├── 01_pybind11/                      # ★ C++↔Python(含 cpp+cmake+README)
│   │   ├── 02_cython_demo/                   # .pyx 渐进加速
│   │   ├── 03_c_api/                         # 纯 CPython C-API
│   │   └── 04_nanobind/                      # pybind11 新一代替代
│   └── 03_speedup/                           # 纯 Python 提速
│       ├── 01_numba/                            # JIT
│       ├── 02_cython_pure/                      # 纯 .py 加 cython 类型
│       └── 03_mypyc/                            # mypyc 笔记
│
├── 07_backend/                           # ═══ ★ 后端工程 ═══
│   ├── 01_web/                              # ★ Web 后端入门与框架
│   │   ├── 00_stdlib_http/                   # 原生 http.server 入门
│   │   ├── 01_flask/                         # 最小应用 / 路由 / 请求响应 / 蓝图错误
│   │   ├── 02_fastapi/                       # 最小应用 / 路由 / 请求响应 / Pydantic 依赖等
│   │   ├── 03_tornado/                       # 最小应用 / 路由 / 请求响应 / 协程
│   │   └── 04_sanic/                         # 最小应用 / 路由 / 请求响应 / 中间件蓝图
│   ├── 02_server/                            # socket/wsgi-asgi/部署
│   ├── 03_database/                          # sqlite/mysql/pg/redis/mongo/sqlalchemy
│   ├── 04_search/                        # ★新增:elasticsearch/opensearch/meilisearch
│   ├── 05_messaging/                         # ★ kafka / rabbitmq / redis-stream / pulsar
│   ├── 06_rpc/                               # ★ grpc/thrift(protobuf 序列化见 04_libraries/03)
│   ├── 07_api/                           # ★新增:REST/GraphQL/OpenAPI 规范 + API 网关(网关归这)
│   ├── 08_auth/                          # ★新增:oauth2/session/rbac 鉴权流程(jwt 库见 04_libraries/09)
│   ├── 09_task_queue/                        # celery 分布式任务(apscheduler 库用法见 04_libraries/07)
│   └── 10_microservice/                      # 服务发现/服务网格/配置中心(API 网关见 07_api)
│
├── 08_data/                              # ═══ ★ 数据 ═══
│   ├── 01_analysis/                          # numpy/pandas/polars
│   ├── 02_visualization/                 # ★新增:matplotlib/plotly/dash/pyecharts
│   ├── 03_engineering/                       # spark(pyspark)/dask/airflow/dbt 数据管道
│   ├── 04_spider/                            # requests+bs4/scrapy/playwright/反爬
│   └── 05_storage/                           # parquet/arrow/hdf5/时序库
│       └── 02_file_formats/
│           ├── 01_formats/                       # 各格式读写(csv/json/excel/parquet...)
│           ├── 02_benchmark/                     # 格式性能对比
│           ├── 03_encoding/                      # 编码处理
│           └── 04_conversion/                    # ★20260821 新增: 格式转换(xlsx→csv 等)
│
├── 09_ai/                                # ═══ ★★ 人工智能(体量最大,独立成世界)═══
│   ├── 01_ml/                                # 机器学习: sklearn/xgboost/lightgbm/特征工程
│   ├── 02_dl/                                # 深度学习: pytorch/tensorflow/训练循环/分布式
│   ├── 03_rl/                            # ★新增:强化学习: gymnasium/stable-baselines3
│   ├── 04_recommend/                     # ★新增:推荐系统: 召回/排序/embedding 检索
│   ├── 05_nlp/                               # 自然语言: transformers/tokenizer/jieba/nltk
│   ├── 06_cv/                                # 计算机视觉: opencv/torchvision/目标检测/分割
│   ├── 07_llm/                               # ★ 大模型: openai/anthropic-api/prompt/RAG/embedding/向量库
│   ├── 08_agent/                             # ★ 智能体: langgraph/autogen/tool-calling/MCP/多智能体
│   ├── 09_audio_speech/                      # 语音: whisper/tts/asr
│   ├── 10_mlops/                             # 模型工程: mlflow/onnx/triton/模型部署与量化
│   └── 11_knowledge_graph/               # ★20260903 新增: 知识图谱(基础/图数据库/构建/推理/应用)
│
└── 10_ops/                               # ═══ ★ 工程化(横切;只放"纯工程活动",不放库用法)═══
    ├── 01_testing/                           # pytest/mock/hypothesis
    ├── 02_lint_format/                       # ruff/black/mypy/pre-commit 代码质量
    ├── 03_packaging/                         # uv/poetry/pyproject/打包发布
    ├── 04_container/                         # docker/k8s 相关 python 工具
    ├── 05_ci_cd/                             # 自动化脚本
    ├── 06_observability/                     # 日志/指标/tracing (opentelemetry)
    ├── 07_security/                          # ★新增:bandit/safety 依赖扫描/密钥检测
    ├── 09_pyright/                          # Pyright LSP + Monaco Editor 学习
        ├── 01_lsp_basics/                       # LSP 协议基础(管道/消息/初始化/补全)
        ├── 02_monaco_basics/                    # 前端基础(HTML/CSS/JS → Monaco)
        ├── 03_lsp_server/                       # 完整 LSP 服务(sync 方案/客户端)
        └── 04_monaco_lsp/                       # ★20260812 Monaco+Pyright 完整 Demo
    └── 10_git/                              # ★20260923 新增: Git 版本控制命令速查
    # 注:cli / config_log 属"库用法",统一在 04_libraries,ops 不重复(见「目录与结构」第 8 条)
│
└── 11_projects/                          # ═══ ★ 项目实战(端到端完整项目)═══
    # 每个子目录是一个可独立运行的完整项目,多文件协作、工程串联
    # 与 01–10 的单文件配方互补:配方学零件,项目学组装
    ├── 01_ntrade_arch_demo/              # ntrade 框架架构学习:6 阶段可运行微缩 demo
    └── 02_bep_gateway_arch_demo/         # bep 网关架构学习:什么时候需要自研网关/注册中心/控制面
```

---

## 根级文件说明

顶层那几个"非配方"文件各司其职,合起来让仓库能一键装、一键测、一键检查:

| 文件 / 目录 | 作用 | 说明 |
|-------------|------|------|
| `README.md` | 总索引 | 每个系列一句话导航,新人从这进 |
| `pyproject.toml` | **项目配置中心** | 三合一:①项目元数据 ②依赖清单(`pip install -e .` 一键装)③工具配置(ruff/mypy/pytest 规则都写这)。**不绑定构建语言** |
| `.python-version` | 声明 Python 版本 | pyenv 等据此自动切版本(本仓库 3.12) |
| `.gitignore` | git 忽略清单 | 缓存、`.venv`、`.env` 密钥、编译产物、AI/数据大文件都不进版本库 |
| `LICENSE` | 开源许可证 | 声明代码使用授权 |
| `CONTRIBUTING.md` | 贡献约定 | 配方风格与提交规范 |
| `.github/workflows/` | CI | 推代码时自动装依赖→跑测试→lint |
> **关于 `CMakeLists.txt`**:它**强绑定 C/C++**——是把 C++ 源码编译成可执行文件/动态库的构建配置。本仓库只有 `06_extending/02_native_ext/01_pybind11/` 用 C++ 写 Python 扩展时才会出现它;纯 Python 配方一律不需要。

---

## 十大区速记

| 区 | 性质 | 一句话 |
|----|------|--------|
| `01_language` | 稳定 | 语法本身,basic→advanced→expert 递进 |
| `02_algorithms` | 稳定 | ★数据结构/经典算法/设计模式 |
| `03_stdlib` | 稳定 | 装机自带、查得最勤的那批 |
| `04_libraries` | 缓慢增长 | pip 装完即用、跨领域的工具型库 |
| `05_frameworks` | 按领域增长 | ★开源应用框架/领域平台(vnpy 等),学架构 + 二开;通用 web 框架在 backend |
| `06_extending` | 稳定 | 太慢/复用 C++ 怎么办,选型光谱 |
| `07_backend` | 无限增长 | 后端工程: web/db/search/mq/rpc/api/auth/task/微服务 |
| `08_data` | 无限增长 | 数据: 分析/可视化/工程/爬虫/存储 |
| `09_ai` | 无限增长 | AI 大世界: ml/dl/rl/推荐/nlp/cv/llm/agent/mlops |
| `10_ops` | 无限增长 | 工程化横切(纯工程活动): 测试/质量/打包/容器/CI/可观测/安全 |
| `11_projects` | 无限增长 | 项目实战: 端到端完整项目,多文件协作,配方学零件、项目学组装 |

---

## 目录与结构

1. **用到再建,不建空壳** —— 目录做到哪块才建哪块,不预先铺一堆空目录占位
   (空目录 git 本来也不跟踪)。设计文档里列出的是"规划",不代表磁盘上都得先建出来。
2. **所有层级目录带两位序号前缀**(`01_ 02_ ...`),阅读顺序即学习/工程顺序;
   工程约定目录(`.github/`)按惯例不加号。
3. **一个库/主题一个子目录,内部按功能拆成多个带序号 `.py`** ——
   以 [`03_stdlib/01_argparse/`](03_stdlib/01_argparse/) 为范式(basic/types/actions/...),
   **不平铺成单个大文件**。
   - **子目录名** 要说明内容，缩写和专业名词在 `README.md` 里解释，
     如 `01_module_dunders`（module dunder = 模块双下划线特殊属性）。
4. **每个主题都放在自己的子目录里**，不直接把 `.py` 散放在上级目录 ——
   以 `03_stdlib/01_argparse/`、`01_language/02_advanced/01_module_dunders/` 为范式。
5. **每个配方子目录都建 `README.md`**（GitHub 自动渲染，IDE Markdown 预览可读）——
   内容格式见下方「新建目录」中的 `README.md` 模板；`00_description.py` 已全部迁移为 `README.md`。
6. **英文术语、缩写、专业名词必须解释** —— 包括英文缩写（`argv`/`nargs`/`dunder`）、
   中文缩写、框架专有名词（`WSGI`/`GIL`/`predicate pushdown`）等，让读者不查文档也能读懂。
   解释位置按**作用范围**选择，不混用：
   - **行内注释**：术语首次出现、一句话能说清 →
     `# argv = argument vector，命令行参数列表`
   - **`demoXX` 函数 docstring**：该 demo 特有的、需 2～3 句说清的术语 →
     在 docstring 末尾加"术语："段落，如：`"""...\\n术语：ufunc = universal function，逐元素向量化函数"""`
   - **`README.md`**：模块/主题级别、跨多个 demo 都要用到的核心概念 →
     放在"## 核心速查"前加"## 核心概念"小节，或直接在速查代码的注释里标注

7. **`README.md` 里凡是引用文件、目录、其他文档的，必须写成可点击超链接** ——
   用 `[显示文字](相对路径)` 格式，不写裸路径文本。
   - 同目录文件：`[01_basic.py](01_basic.py)`
   - 子目录：`[01_numpy/](01_numpy/)`
   - 跨目录：`[flask README](../01_flask/README.md)`
   - 错误示例：`见 03_stdlib/01_argparse/01_basic.py`（不可点击，禁止）

8. **`04_libraries` 与 `10_ops` 分工** —— "某个库怎么用"(含 cli/config/log 等工具库)归 `04_libraries`;
   "纯工程活动/流程"(测试/代码质量/打包/容器/CI/可观测)归 `10_ops`,两边不重复。

---

## 命名

1. **项目名 `pycookbook`**(不是 python-cookbook)。
2. **别把顶层命名为 `python` 或 `test`** —— 会和解释器概念、pytest/标准库 `test` 混淆。
3. **新建方案/设计类文档时，文件名 = `YYYYMMDD_NN_内容摘要.md`**（日期在前 + 序号 + 简要内容），
   如 `00_design/20260908_01_架构拆解与重构方案.md`；不叫泛化的 `design.md` / `plan.md`。
   同目录后续文档序号递增（02_、03_…）；文档内修订记录用表格 `| 序号 | 时间 | 简要内容 |` 逐行追加。

---

## 新建目录

在 `03_stdlib/` 等大区下新增主题子目录时，按此清单逐项完成：

1. **先 `ls` 看目录** —— 查看现有序号，确认不冲突再取 `NN_topic/` 双位数序号名
2. **写 .py 文件** —— 每个 demo 独立一个文件，序号命名（`01_basic.py`、`02_advanced.py`）
3. **写 README.md** —— 格式：文件表格 + 运行说明 + 核心概念表 + 核心速查代码块；每个可运行脚本单独一个 `### 脚本名` 小节（运行命令、参数、执行流程、预期输出/接口；常驻 / 多进程补端口与停止方式），不能只写一个总命令或表格一行
4. **更新本文档的完整目录树** —— 在对应大区下加 `├── NN_topic/` 条目
5. **更新 [README.md](README.md)** —— 如有需要，更新目录导航表

`README.md` 模板（参照 [10_itertools/README.md](03_stdlib/10_itertools/README.md)）：

````markdown
# 模块名 —— 一句话主题

补充说明。

| 文件 | 内容 |
|------|------|
| `01_basic.py` | xxx |

## 运行

### 01_basic.py

- 作用：xxx
- 参数：`--help` / `--xxx`

```bash
python 01_basic.py
```

预期输出：xxx（常驻 / HTTP / 多进程脚本补端口、停止方式、请求示例与常见问题）。

**容易看不懂的地方**：xxx（平台判断、魔法签名、隐藏行为等，解释后同步补到这里和源码注释）。

## 核心概念

| 函数/类 | 一句话 |
|----------|--------|
| `xxx()` | xxx |

## 核心速查

```python
import xxx
# 常用代码
```
````

`.py` 文件模板（参照 [10_itertools/01_infinite.py](03_stdlib/10_itertools/01_infinite.py)）：

```python
"""模块名 分类 —— 主题1、主题2、主题3

Python 3.12。
运行: python 01_basic.py

演示：
  ① 功能A：一句话说明
  ② 功能B：一句话说明
"""

# ---------------------------------------------------------------------------
# ① 功能A
# ---------------------------------------------------------------------------

def demo01_功能名():
    """① 一句话说明这个 demo"""
    print("① 标题")
    # 演示代码

if __name__ == "__main__":
    demo01_功能名()
    demo02_功能名()
```

---

## 代码配方

1. **纯语法用可运行 `.py` + `print` 展示** —— 每个文件能直接 `python xx.py` 跑,
   打印出运行结果一目了然(不用 `assert`);报错分支用 `SystemExit` 捕获后打印说明,不让程序中断。
   重框架/重环境的用 `.md` 笔记(Django、pybind11、部署)。
2. **打印展示要直观** —— 结果逐字段打印,并带上类型:`print("  x:", x, type(x))`;
   不要一行 dump 整个对象;多个用例用 `① ② ③` 小标题分隔。
3. **`if __name__ == "__main__":` 里只放调用** —— 每段演示封装成 `demo序号_xxx()` 函数
   (如 `demo01_basic()` / `demo02_types()`),序号对应 docstring 里的 ① ② ③;
   主块只剩一串调用,实现都写在上面。
4. **换行看语义,不为拆而拆** —— 只有"命令行参数列表"(模拟 argv 的字符串序列,
   如 `parse_args(["input.txt", "-o", "out.txt"])`)才一行一参数地拆开、体现"这是命令行";
   **普通函数的关键字参数一行写完**(如 `df.to_parquet(path, engine="pyarrow", compression="snappy")`)。
5. **demo 产出写到脚本旁 `data/` 目录**(已被 `.gitignore` 忽略),不用 `tempfile`。
6. **文件顶部注释与 README 写清怎么使用** —— 顶部注释写清所属标准库/三方库及版本、Python 版本、运行或安装方式（三方库 API 变动大，如 pydantic v1→v2 破坏性升级）；README 里每个可运行脚本都要有独立 `### 脚本名` 小节，写清运行命令、参数（`--help`）、执行流程、预期输出 / 接口字段；常驻 / HTTP / 多进程 / 有状态脚本补充端口、请求示例、停止 / 清理与常见问题，不能只写总命令或文件表格一行；内部模块注明「不单独运行」。精简 / 重写 README 后逐个核对目录内全部可运行脚本，不能漏掉兄弟脚本。
7. **注释和 docstring 一律用中文**。
8. **配方代码注释要详细，不能省** —— 每一个非显而易见的语句都要加行内注释，说清楚"这是什么、为什么这么写"；
   初学者对照代码和注释应能读懂，不需要额外查文档。
   参考标准：`stats.strip_dirs()  # 去掉文件路径前缀，只保留文件名`。
9. **详细注释写在第一次出现处，后续只留行内注释** —— 某个 API 或概念的完整说明（参数规则、行为说明）
   只在文件里第一次出现时写全，后续调用处只加一句行内注释，避免重复。
   例：`print_stats` 的参数规则注释写在第一次调用前，后续 demo 里只写 `# 文件名含 xx 的行`。
10. **等价写法注释分多行写，不连在一行** —— 用 `#   逐行` 的形式展开，让读者能逐句对应理解：
    ```
    # 等价写法：
    #   pr = cProfile.Profile()
    #   pr.enable()
    #   main_workflow()
    #   pr.disable()
    ```
11. **给的 demo 必须是可执行的**,写完实际跑一遍确认输出正常再算完成。
12. **依赖统一锁在 `pyproject.toml`** —— 换机器一键 `pip install -e .` 装齐。
13. **按阶段、按职责拆分示例代码，入口与内部模块分开命名** —— 学习代码要能一步一步读，写之前先按阶段 / 职责规划文件，不要先堆成长文件。可独立运行的入口按学习顺序用两位序号（`01_`、`02_`…）；被入口导入或由入口以子进程启动的内部模块用语义名（`common.py`、`upstream.py`、`worker_service.py`）不加序号，并在 README 文件表中注明角色与是否可单独运行。单文件混入多个职责（如服务端 + 客户端 + 自测、worker + upstream + 演示编排）或约 150 行以上时必须拆分，超过 200 行除接口桩 / 数据表等特殊文件外一律拆；通用配方把独立 demo 组拆成可单独运行的语义阶段模块，原编号脚本保留为入口按顺序调用；项目 demo 按职责拆内部模块，入口只保留编排与清理。不要把单一职责的小脚本按类 / 函数过度拆文件。拆分或改名后同步更新根 README、目录 README 与所有文档引用，并检索旧文件名、旧参数确认无残留。
14. **回答过的问题要落到注释和 README** —— 用户问到、而 README 或注释未解释清楚的易混代码行 / 参数 / 字段 / 平台判断 / 隐藏行为，回答后同步写进对应源码注释或函数 docstring，并在该脚本的 README 小节补「容易看不懂的地方」条目；不能只在聊天里解释。
15. **解析参数后打印实际参数** —— 使用 `argparse` 的脚本在 `parse_args` 后立即执行 `print(f"[参数] {vars(args)}", flush=True)`；命令行传参和调试预设两种方式都打印，便于确认实际生效参数。
16. **继承父类时写清方法归属** —— 继承框架 / 标准库基类的示例或代码，在类 docstring、方法注释或 README 中逐项说明：哪些是重写父类方法（父类有同名实现，是否调用 `super()`）、哪些是父类约定调用但无默认实现的方法（框架按名字动态调用，如 `do_GET` / `do_POST`）、哪些是子类新增辅助方法（如 `_send_json`）；写清谁调用、做什么，不要把约定实现称作重写。
17. **客户端示例一个请求一个函数** —— 调用多个 HTTP / RPC 接口的客户端示例或工具，每个接口调用单独写成语义函数（如 `get_health` / `post_compute` / `get_status`），docstring 注明请求方法、路径、参数与返回或打印内容；通用请求发送封装为 `request()` / `http_request()` 辅助函数，`main()` 只做参数解析、顺序编排与统一异常处理，避免把多个请求调用堆在 `main()` 里。

---

## 扩展策略(体量失控时)

当 `09_ai/` 将来自己就长到几百个文件、依赖(torch/cuda 几个 G)重到拖累纯语法 demo 时 —— **拆成多仓库(polyrepo)**:

- `pycookbook` → 只留 `language/algorithms/stdlib/libraries/extending`(**稳定核心**)
- `ai-cookbook`、`backend-cookbook`、`frameworks`(vnpy 等重框架)→ 各自独立 repo,独立依赖、独立 CI

**依赖差异大到互相拖累时,就是该拆仓的信号。**

---

> 新习惯确立后追加到这里,保持一句话一条、可执行、不啰嗦。
