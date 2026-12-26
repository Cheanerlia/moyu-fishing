"""静态游戏数据：鱼种、钓场、鱼竿、成就。只读，不含逻辑。"""
from dataclasses import dataclass, field

WEATHERS = ("晴", "雨", "雪", "夜")
RARITIES = ("普通", "稀有", "史诗", "传说")
RARITY_COLOR = {"普通": "#cccccc", "稀有": "#4fc3f7", "史诗": "#ba68c8", "传说": "#ffd54f"}


@dataclass(frozen=True)
class Fish:
    id: str
    emoji: str
    name: str
    rarity: str
    size: tuple            # (最小cm, 最大cm)
    price: int             # 基础金币，实际按尺寸浮动
    quip: str = ""         # 梗文案
    weathers: tuple = ()   # 限定天气，空 = 全天候
    boost: dict = field(default_factory=dict)  # 特定天气权重倍率


_ALL = [
    Fish("crucian", "🐟", "小鲫鱼", "普通", (8, 25), 5, "平平无奇，像周二的下午"),
    Fish("tropical", "🐠", "热带鱼", "普通", (5, 15), 8, "颜色很骚，像你没写完的需求"),
    Fish("crab", "🦀", "螃蟹", "普通", (5, 20), 10, "横着走，像周五 17:59 的你"),
    Fish("boot", "🥾", "旧靴子", "普通", (15, 35), 1, "恭喜，钓到了别人的摸鱼证据"),
    Fish("puffer", "🐡", "河豚", "稀有", (10, 30), 30, "一生气就鼓起来，像评审会上的你"),
    Fish("turtle", "🐢", "乌龟", "稀有", (15, 60), 45, "它也在摸鱼，而且摸了八十年"),
    Fish("shoe", "👞", "皮鞋", "史诗", (25, 35), 66, "上面有老板的味道，快扔回去"),
    Fish("koi", "🐉", "锦鲤", "传说", (30, 90), 300, "转发它，本周不加班",
         boost={"雨": 3, "夜": 2}),
    Fish("bonus", "💰", "年终奖", "传说", (1, 10), 500, "醒醒，该上班了"),
    Fish("carp", "🐟", "大鲤鱼", "普通", (25, 70), 12, "一跃龙门，一跃下班", boost={"雨": 2}),
    Fish("frog", "🐸", "青蛙", "普通", (4, 12), 6, "孤寡，但自由", boost={"雨": 3}),
    Fish("shrimp", "🦐", "大虾", "普通", (6, 15), 9, "弯了，像你的脊椎"),
    Fish("squid", "🦑", "鱿鱼", "稀有", (15, 50), 36, "会喷墨，适合甩锅", boost={"夜": 2}),
    Fish("snake", "🐍", "水蛇", "稀有", (40, 120), 50, "它不是鱼，但这里它说了算"),
    Fish("key", "🗝️", "神秘钥匙", "史诗", (8, 15), 88, "能打开什么？大概是下班的门"),
    Fish("octopus", "🐙", "章鱼", "稀有", (20, 80), 40, "八只手同时写周报"),
    Fish("lobster", "🦞", "龙虾", "稀有", (15, 45), 42, "红了，像你的加班脸"),
    Fish("shark", "🦈", "鲨鱼", "史诗", (80, 250), 150, "鱼塘霸主，今天归你了"),
    Fish("whale", "🐋", "鲸鱼", "史诗", (200, 800), 200, "一钓暴富，说的就是你"),
    Fish("star", "✨", "星空鱼", "传说", (10, 30), 400, "只在夜里出现，像你的灵感",
         weathers=("夜",)),
    # 隐藏鱼：不进入任何钓场鱼池，只能在编译窗口按 F 捕获。
    Fish("codefish", "💾", "代码鱼", "史诗", (10, 42), 120,
         "它不在需求文档里，却出现在每次上线前夜"),
]
FISH = {f.id: f for f in _ALL}


@dataclass(frozen=True)
class Spot:
    name: str
    cost: int              # 解锁金币，0 = 初始开放
    water: str             # 水面主色
    pool: tuple            # ((fish_id, 基础权重), ...)


SPOTS = (
    Spot("公司喷泉", 0, "#1f8fb2", (
        ("crucian", 40), ("tropical", 20), ("crab", 12), ("boot", 10),
        ("puffer", 8), ("turtle", 5), ("shoe", 2), ("koi", 1), ("bonus", 0.5),
    )),
    Spot("城郊芦苇荡", 500, "#3c8f5a", (
        ("crucian", 25), ("carp", 20), ("frog", 15), ("shrimp", 15), ("boot", 8),
        ("squid", 6), ("snake", 5), ("key", 2), ("koi", 1.5), ("bonus", 0.5),
    )),
    Spot("远海码头", 3000, "#14406e", (
        ("squid", 20), ("puffer", 15), ("octopus", 12), ("lobster", 12), ("boot", 8),
        ("shark", 4), ("whale", 3), ("star", 1.5), ("bonus", 0.5),
    )),
)


@dataclass(frozen=True)
class Rod:
    name: str
    cost: int
    wait_mul: float   # 等待咬钩时间倍率，越小越快
    window: float     # 提竿反应窗口（秒）
    boost: float      # 史诗/传说权重加成


RODS = (
    Rod("竹竿", 0, 1.00, 0.9, 0.0),
    Rod("玻璃钢竿", 300, 0.85, 1.1, 0.3),
    Rod("碳素竿", 1200, 0.70, 1.3, 0.8),
    Rod("金龙鱼竿", 5000, 0.50, 1.6, 1.5),
)

ACHIEVEMENTS = (
    ("first", "开张了", "钓起第一条鱼"),
    ("legend", "传说降临", "钓起一条传说鱼"),
    ("casts100", "百竿老兵", "累计甩竿 100 次"),
    ("miss10", "跑鱼大师", "累计跑鱼 10 次"),
    ("rich", "小目标", "累计赚取 10000 金币"),
    ("dex", "图鉴大师", "集齐全部 21 种鱼（含隐藏鱼）"),
    ("streak5", "手感火热", "连钓 5 竿"),
    ("giant", "巨物出没", "钓起 80cm 以上的巨物"),
    ("code", "另一个世界", "在编译窗口捕获代码鱼"),
)
