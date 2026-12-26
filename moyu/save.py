"""存档读写：JSON、原子写入、损坏自动回退默认值。"""
import copy
import json
import os

from . import config

DEFAULT = {
    "coins": 0,
    "rod": 0,            # 当前装备鱼竿索引
    "rods": [0],         # 已拥有鱼竿
    "spots": [0],        # 已解锁钓场
    "dex": {},           # fish_id -> {"n": 条数, "max": 最大尺寸cm}
    "stats": {"casts": 0, "caught": 0, "miss": 0, "earned": 0, "best_streak": 0},
    "achievements": [],
    "performance": 0,     # 编译小游戏产出的第二套统计，不替代金币
    "build_stats": {"succeeded": 0, "failed": 0, "fixed": 0},
    "effects": {"lucky_casts": 0, "qte_bonus": 0, "boot_casts": 0},
}


def load(path=None):
    path = path or config.SAVE_PATH
    store = copy.deepcopy(DEFAULT)
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for key, value in data.items():
            if key in ("stats", "build_stats", "effects") and isinstance(value, dict):
                store[key].update(value)
            elif key in store:
                store[key] = value
    except Exception:
        pass  # 文件不存在或损坏：用默认存档重开，不崩游戏
    return store


def save(store, path=None):
    path = path or config.SAVE_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)  # 原子替换，断电也不会写出半个文件
