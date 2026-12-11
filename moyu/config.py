"""路径与全局常量。存档默认在 %APPDATA%/MoyuFishing，日志在 %TEMP%/MoyuFishing。

测试或便携运行可用环境变量 MOYU_FISH_HOME 覆盖存档目录。
"""
import os

APP_NAME = "MoyuFishing"


def data_dir():
    override = os.environ.get("MOYU_FISH_HOME")
    if override:
        return override
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, APP_NAME)


SAVE_PATH = os.path.join(data_dir(), "save.json")
LOG_DIR = os.path.join(os.environ.get("TEMP") or os.path.expanduser("~"), APP_NAME)
ERROR_LOG = os.path.join(LOG_DIR, "error.log")
