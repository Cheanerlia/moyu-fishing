"""核心游戏状态机。不依赖 PyQt，时间由外部注入（秒），可完整单元测试。

状态机：idle --press--> charging --release--> waiting --到时--> bite
        bite --press(左键)--> 普通/稀有鱼: caught --2.4s--> idle
        bite --press(左键)--> 史诗/传说鱼: fight（拉扯 QTE）
        fight --左右交替点击达标--> caught（金币 +20%）
        fight --超时--> miss（断线，连钓清零）
        bite --超时不提竿--> miss

pause()/resume() 用于老板键：隐藏期间冻结全部游戏计时。
"""
import math
import random

from .data import ACHIEVEMENTS, FISH, RODS, SPOTS, WEATHERS

# 拉扯 QTE：稀有度 -> (需要交替点击次数, 限时秒)
FIGHT = {"史诗": (8, 4.0), "传说": (12, 6.0)}
FIGHT_BONUS = 1.2  # 拉扯成功金币加成


class Game:
    CAST_WAIT = (2.0, 7.0)      # 基础咬钩等待区间（秒）
    WEATHER_SECONDS = 120.0     # 每种天气持续时间

    def __init__(self, store, rng=None):
        self.store = store
        self.rng = rng or random.Random()
        self.state = "idle"
        self.spot_idx = 0
        self.weather = self.rng.choice(WEATHERS)
        self.weather_until = self.WEATHER_SECONDS
        self.power = 0.0
        self.streak = 0
        self.caught = None        # {"fish","size","coins","record","fought"}
        self.msg = ""
        self.notices = []         # [[文本, 过期时间], ...]
        self.dirty = False        # 有需要落盘的变更时置 True，由 UI 保存
        self.shop_open = False
        self.hooked = None        # 咬钩抽中的鱼（拉扯对象）
        self.fight_hits = 0       # 有效交替点击次数
        self.fight_need = 0
        self.fight_total = 0.0    # 本场拉扯总时长（编译奖励可 +2 秒）
        self.fight_next = None    # 下一键："L"/"R"，None = 任意键开始
        self._fight_until = 0.0
        self._paused_at = None
        self._charge_t = self._bite_at = self._bite_end = self._until = 0.0

    @property
    def rod(self):
        return RODS[self.store["rod"]]

    @property
    def spot(self):
        return SPOTS[self.spot_idx]

    @property
    def stats(self):
        return self.store["stats"]

    @property
    def fight_deadline(self):
        return self._fight_until

    def notice(self, text, now, duration=3.0):
        self.notices.append([text, now + duration])
        self.notices = self.notices[-4:]

    def tick(self, now):
        if self._paused_at is not None:
            return  # 老板键隐藏中：全冻结
        if now >= self.weather_until:
            old = self.weather
            self.weather = self.rng.choice([w for w in WEATHERS if w != old])
            self.weather_until = now + self.WEATHER_SECONDS
            self.notice(f"天气变化：{old} → {self.weather}", now)
        if self.state == "charging":
            self.power = (math.sin((now - self._charge_t) * 4) + 1) / 2
        elif self.state == "waiting" and now >= self._bite_at:
            self.state = "bite"
            self._bite_end = now + self.rod.window
        elif self.state == "bite" and now > self._bite_end:
            self._miss(now, "鱼跑了……它甚至回头看了你一眼")
        elif self.state == "fight" and now > self._fight_until:
            self._miss(now, "大鱼挣脱了……鱼线空了，你的心也空了")
        elif self.state in ("caught", "miss") and now > self._until:
            self.state = "idle"
        self.notices = [n for n in self.notices if n[1] > now]

    def press(self, now, button="L"):
        if self.shop_open:
            return
        if self.state == "fight":
            self._reel(button, now)
            return
        if button != "L":
            return  # 蓄力/提竿只认左键，右键留给拉扯 QTE
        if self.state == "idle":
            self.state = "charging"
            self._charge_t = now
        elif self.state == "bite":
            self._hook(now)

    def release(self, now):
        if self._paused_at is not None:
            return
        if self.state == "charging":
            self.state = "waiting"
            self._bite_at = now + self.rng.uniform(*self.CAST_WAIT) * self.rod.wait_mul
            self.stats["casts"] += 1
            effects = self.store["effects"]
            for key in ("lucky_casts", "boot_casts"):
                if effects[key] > 0:
                    effects[key] -= 1
            self.dirty = True

    def pause(self, now):
        """老板键隐藏：记录暂停点，tick/输入全部冻结。"""
        self._paused_at = now

    def resume(self, now):
        """恢复：把所有内部截止时间平移暂停时长，就像没离开过。"""
        if self._paused_at is None:
            return
        delta = now - self._paused_at
        for attr in ("_charge_t", "_bite_at", "_bite_end", "_until",
                     "_fight_until", "weather_until"):
            value = getattr(self, attr)
            if value:
                setattr(self, attr, value + delta)
        self.notices = [[text, expire + delta] for text, expire in self.notices]
        self._paused_at = None

    def pool(self):
        """当前钓场 + 天气下的有效鱼池：[(Fish, 权重), ...]"""
        out = []
        for fid, w in SPOTS[self.spot_idx].pool:
            fish = FISH[fid]
            if fish.weathers and self.weather not in fish.weathers:
                continue
            if fish.rarity in ("史诗", "传说"):
                w *= 1 + self.rod.boost
            w *= fish.boost.get(self.weather, 1)
            effects = self.store["effects"]
            if fish.rarity == "传说" and effects["lucky_casts"] > 0:
                w *= 5
            if fish.id == "boot" and effects["boot_casts"] > 0:
                w *= 12
            out.append((fish, w))
        return out

    def _hook(self, now):
        """提竿：抽鱼。史诗/传说进入拉扯 QTE，其余直接结算。"""
        fishes, weights = zip(*self.pool())
        self.hooked = self.rng.choices(fishes, weights=weights)[0]
        if self.hooked.rarity in FIGHT:
            self.fight_need, seconds = FIGHT[self.hooked.rarity]
            effects = self.store["effects"]
            if effects["qte_bonus"] > 0:
                seconds += 2.0
                effects["qte_bonus"] -= 1
            self.fight_total = seconds
            self.fight_hits = 0
            self.fight_next = None
            self._fight_until = now + seconds
            self.state = "fight"
        else:
            self._land(now)

    def _reel(self, button, now):
        """拉扯收线：左右键严格交替才计数，点错不惩罚（只浪费时间）。"""
        if button not in ("L", "R"):
            return
        if self.fight_next is not None and button != self.fight_next:
            return
        self.fight_hits += 1
        self.fight_next = "R" if button == "L" else "L"
        if self.fight_hits >= self.fight_need:
            self._land(now, fought=True)

    def _miss(self, now, msg):
        self.state = "miss"
        self.msg = msg
        self.streak = 0
        self.stats["miss"] += 1
        self._until = now + 1.5
        self.dirty = True
        self._achievements(now)

    def _land(self, now, fought=False):
        fish = self.hooked
        lo, hi = fish.size
        size = round(self.rng.uniform(lo, hi), 1)
        ratio = (size - lo) / (hi - lo) if hi > lo else 0.5
        coins = max(1, round(fish.price * (0.6 + 0.8 * ratio))) + self.streak * 2
        if fought:
            coins = round(coins * FIGHT_BONUS)
        entry = self.store["dex"].setdefault(fish.id, {"n": 0, "max": 0.0})
        record = entry["n"] > 0 and size > entry["max"]
        entry["n"] += 1
        entry["max"] = max(entry["max"], size)
        self.store["coins"] += coins
        self.stats["caught"] += 1
        self.stats["earned"] += coins
        self.streak += 1
        self.stats["best_streak"] = max(self.stats["best_streak"], self.streak)
        self.caught = {"fish": fish, "size": size, "coins": coins,
                       "record": record, "fought": fought}
        self.state = "caught"
        self._until = now + 2.4
        self.dirty = True
        self._achievements(now)

    def switch_spot(self, idx, now):
        if not 0 <= idx < len(SPOTS) or idx == self.spot_idx:
            return
        spot = SPOTS[idx]
        if idx not in self.store["spots"]:
            if self.store["coins"] < spot.cost:
                self.notice(f"金币不足：解锁【{spot.name}】需要 {spot.cost} 金币", now)
                return
            self.store["coins"] -= spot.cost
            self.store["spots"].append(idx)
            self.notice(f"解锁新钓场【{spot.name}】！", now)
        self.spot_idx = idx
        self.state = "idle"
        self.notice(f"来到【{spot.name}】", now)
        self.dirty = True

    def buy_rod(self, idx, now):
        if not 0 <= idx < len(RODS):
            return
        rod = RODS[idx]
        if idx in self.store["rods"]:
            self.store["rod"] = idx
            self.notice(f"换上【{rod.name}】", now)
        elif self.store["coins"] >= rod.cost:
            self.store["coins"] -= rod.cost
            self.store["rods"].append(idx)
            self.store["rod"] = idx
            self.notice(f"购入并装备【{rod.name}】！", now)
        else:
            self.notice(f"金币不足：【{rod.name}】需要 {rod.cost} 金币", now)
        self.dirty = True

    def apply_build_result(self, result, now):
        """把编译结果转成按竿数消耗的钓鱼效果，暂停不会消耗效果。"""
        kind = result.get("kind", "failed")
        reward = result.get("performance", 0)
        self.store["performance"] += reward
        stats = self.store["build_stats"]
        stats["fixed"] += result.get("fixed", 0)
        if kind == "failed":
            stats["failed"] += 1
            self.store["effects"]["boot_casts"] = 3
            text = f"构建失败：绩效 +{reward}；下 3 竿旧靴子权重提升"
        else:
            stats["succeeded"] += 1
            if kind == "clean":
                self.store["effects"]["lucky_casts"] = 3
                text = f"构建完成：绩效 +{reward}；下 3 竿传说鱼权重提升"
            else:
                self.store["effects"]["qte_bonus"] = 1
                text = f"构建完成（有警告）：绩效 +{reward}；下次拉扯 +2 秒"
        self.notice(text, now, duration=4.0)
        self.dirty = True

    def catch_code_fish(self, now):
        """在编译窗口按 F 捕获隐藏鱼，复用正常钓获与图鉴逻辑。"""
        self.hooked = FISH["codefish"]
        self._land(now)

    def _achievements(self, now):
        got = self.store["achievements"]
        stats = self.stats

        def unlock(aid):
            if aid not in got:
                got.append(aid)
                name = next(n for i, n, _ in ACHIEVEMENTS if i == aid)
                self.notice(f"🏆 成就解锁【{name}】", now, 4.0)

        if stats["caught"] >= 1:
            unlock("first")
        if stats["casts"] >= 100:
            unlock("casts100")
        if stats["miss"] >= 10:
            unlock("miss10")
        if stats["earned"] >= 10000:
            unlock("rich")
        if stats["best_streak"] >= 5:
            unlock("streak5")
        if len(self.store["dex"]) >= len(FISH):
            unlock("dex")
        if self.caught:
            if self.caught["fish"].rarity == "传说":
                unlock("legend")
            if self.caught["fish"].id == "codefish":
                unlock("code")
            if self.caught["size"] >= 80:
                unlock("giant")
