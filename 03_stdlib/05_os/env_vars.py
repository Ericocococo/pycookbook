"""os 环境变量基础 —— 读取 / 写入删除 / 展开

标准库，无需安装。Python 3.12。
运行: python env_vars.py
（由 04_env.py 按顺序调用；也可单独运行）

演示：
  ① os.environ 读取：keys() / __getitem__ / get(default)
  ② os.getenv / os.environ[] 写入 / del / pop
  ③ os.path.expandvars 展开字符串中的变量
"""
import os


def demo01_read():
    """① os.environ 读取:keys() / __getitem__ / get(default)"""
    print("① os.environ 读取:")
    print("  类型:", type(os.environ))

    # keys():所有变量名(懒惰视图,不是列表)
    all_keys = list(os.environ.keys())
    print("  变量总数:", len(all_keys))
    print("  前 5 个键:", all_keys[:5])

    # __getitem__:键不存在则 KeyError
    try:
        path_val = os.environ["PATH"]
        print("  PATH 前 60 字符:", path_val[:60], "...")
    except KeyError as e:
        print("  PATH 不存在:", e)

    # get:不存在时返回默认值,不抛异常
    missing = os.environ.get("NOT_EXIST_VAR_XYZ_DEMO", "默认值")
    print("  get('NOT_EXIST...', '默认值'):", missing)

    # in 检测:更高效的存在性判断
    print("  'PATH' in environ:", "PATH" in os.environ)
    print("  'GHOST_VAR' in environ:", "GHOST_VAR_XYZ" in os.environ)


def demo02_write_del():
    """② os.getenv / os.environ[] 写入 / del / pop"""
    print("② 写入、删除环境变量:")

    # os.getenv 等价于 os.environ.get
    val = os.getenv("NOT_EXIST_VAR_XYZ_DEMO", "getenv默认值")
    print("  os.getenv('NOT_EXIST...', ...):", val)

    # 写入新变量(值必须是字符串)
    os.environ["MY_DEMO_VAR"] = "hello_os"
    print("  写入后 MY_DEMO_VAR:", os.environ["MY_DEMO_VAR"])

    # 修改已有变量
    os.environ["MY_DEMO_VAR"] = "updated_value"
    print("  修改后 MY_DEMO_VAR:", os.environ["MY_DEMO_VAR"])

    # del:删除变量,不存在则 KeyError
    del os.environ["MY_DEMO_VAR"]
    print("  del 后 MY_DEMO_VAR 存在:", "MY_DEMO_VAR" in os.environ)

    # pop:删除并返回值,键不存在时返回默认值(不报错)
    os.environ["POP_ME"] = "bye"
    popped = os.environ.pop("POP_ME", "not_found")
    print("  pop('POP_ME')        :", popped)
    print("  pop('GHOST_VAR_XYZ') :", os.environ.pop("GHOST_VAR_XYZ", "not_found"))


def demo03_expandvars():
    """③ os.path.expandvars 展开字符串中的变量"""
    print("③ os.path.expandvars:")
    os.environ["GREET_DEMO"] = "world"

    # Windows 支持 %VAR% 写法;Unix/Windows 均支持 $VAR 写法
    if os.name == "nt":
        tpl_pct = "Hello, %GREET_DEMO%!"
        tpl_dol = "Hello, $GREET_DEMO!"
        print("  expandvars('%GREET_DEMO%'):", os.path.expandvars(tpl_pct))
        print("  expandvars('$GREET_DEMO') :", os.path.expandvars(tpl_dol))
    else:
        print("  expandvars('$GREET_DEMO')  :", os.path.expandvars("Hello, $GREET_DEMO!"))
        print("  expandvars('${GREET_DEMO}'):", os.path.expandvars("Hello, ${GREET_DEMO}!"))

    # 未定义的变量原样保留(不报错)
    if os.name == "nt":
        undef_tpl = "%UNDEFINED_XYZ_DEMO%"
    else:
        undef_tpl = "$UNDEFINED_XYZ_DEMO"
    print("  未定义变量原样保留:", os.path.expandvars(undef_tpl))

    del os.environ["GREET_DEMO"]


def main():
    """按顺序运行本阶段全部 demo。"""
    demo01_read()
    print()
    demo02_write_del()
    print()
    demo03_expandvars()


if __name__ == "__main__":
    main()
