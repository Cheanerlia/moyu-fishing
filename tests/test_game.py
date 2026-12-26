"""状态机与数值的单元测试，不需要 PyQt。"""
import copy
import random
import unittest

from moyu.data import FISH, RODS, SPOTS
from moyu.game import FIGHT, Game
from moyu.save import DEFAULT


def make_game():
    return Game(copy.deepcopy(DEFAULT), rng=random.Random(42))


def drive_to_bite(game, start=0.0):
    """推进时间直到咬钩，返回当前时间。"""
    t = start
    while game.state == "waiting":
        t += 0.5
        game.tick(t)
        if t > start + 60:
            raise AssertionError("永远等不到咬钩，状态机异常")
    return t


class FlowTest(unittest.TestCase):
    def test_full_catch_flow(self):
        g = make_game()
        g.press(0.0)
        self.assertEqual(g.state, "charging")
        g.tick(0.5)
        self.assertTrue(0.0 <= g.power <= 1.0)
        g.release(0.5)
        self.assertEqual(g.state, "waiting")
        self.assertEqual(g.stats["casts"], 1)
        t = drive_to_bite(g, 0.5)
        self.assertEqual(g.state, "bite")
        g.press(t + 0.1)
        self.assertEqual(g.state, "caught")
        self.assertEqual(g.stats["caught"], 1)
        self.assertGreater(g.store["coins"], 0)
        self.assertEqual(len(g.store["dex"]), 1)
        self.assertEqual(g.streak, 1)
        self.assertIn("first", g.store["achievements"])
        g.tick(t + 5.0)
        self.assertEqual(g.state, "idle")

    def test_miss_resets_streak(self):
        g = make_game()
        g.streak = 3
        g.press(0.0)
        g.release(0.1)
        t = drive_to_bite(g, 0.1)
        g.tick(t + g.rod.window + 0.2)  # 不提竿，等鱼跑
        self.assertEqual(g.state, "miss")
        self.assertEqual(g.streak, 0)
        self.assertEqual(g.stats["miss"], 1)

    def test_press_ignored_when_shop_open(self):
        g = make_game()
        g.shop_open = True
        g.press(0.0)
        self.assertEqual(g.state, "idle")


class PoolTest(unittest.TestCase):
    def test_weather_limited_fish(self):
        g = make_game()
        g.spot_idx = 2  # 远海码头
        g.weather = "晴"
        self.assertNotIn("star", [f.id for f, _ in g.pool()])  # 星空鱼仅夜晚
        g.weather = "夜"
        self.assertIn("star", [f.id for f, _ in g.pool()])

    def test_rod_boost_raises_rare_weight(self):
        g = make_game()
        g.weather = "晴"
        base = dict((f.id, w) for f, w in g.pool())
        g.store["rod"] = 3  # 金龙鱼竿 boost=1.5
        boosted = dict((f.id, w) for f, w in g.pool())
        self.assertAlmostEqual(boosted["koi"], base["koi"] * 2.5)
        self.assertAlmostEqual(boosted["crucian"], base["crucian"])  # 普通鱼不受影响


class EconomyTest(unittest.TestCase):
    def test_buy_rod_requires_coins(self):
        g = make_game()
        g.buy_rod(3, 0.0)
        self.assertEqual(g.store["rod"], 0)  # 买不起，装备不变
        g.store["coins"] = 6000
        g.buy_rod(3, 0.0)
        self.assertEqual(g.store["rod"], 3)
        self.assertEqual(g.store["coins"], 1000)
        self.assertIn(3, g.store["rods"])

    def test_unlock_spot(self):
        g = make_game()
        g.switch_spot(2, 0.0)
        self.assertEqual(g.spot_idx, 0)  # 钱不够，原地不动
        g.store["coins"] = 3000
        g.switch_spot(2, 0.0)
        self.assertEqual(g.spot_idx, 2)
        self.assertEqual(g.store["coins"], 0)
        self.assertIn(2, g.store["spots"])
        g.spot_idx = 0
        g.switch_spot(2, 0.0)  # 已解锁的钓场不再收费
        self.assertEqual(g.store["coins"], 0)


class WeatherTest(unittest.TestCase):
    def test_weather_rotates_and_differs(self):
        g = make_game()
        old = g.weather
        g.tick(Game.WEATHER_SECONDS + 1)
        self.assertNotEqual(g.weather, old)
        self.assertGreater(g.weather_until, Game.WEATHER_SECONDS + 1)


def make_fight_game(fish_id="koi"):
    """强制鱼池只有指定鱼，驱动到提竿后的状态。"""
    g = make_game()
    g.pool = lambda: [(FISH[fish_id], 1.0)]
    g.press(0.0)
    g.release(0.1)
    t = drive_to_bite(g, 0.1)
    g.press(t + 0.05)  # 提竿
    return g, t + 0.05


class FightTest(unittest.TestCase):
    def test_legend_triggers_fight(self):
        g, _ = make_fight_game("koi")
        self.assertEqual(g.state, "fight")
        self.assertEqual(g.fight_need, FIGHT["传说"][0])

    def test_small_fish_skips_fight(self):
        g, _ = make_fight_game("crucian")
        self.assertEqual(g.state, "caught")
        self.assertFalse(g.caught["fought"])

    def test_alternate_clicks_land_with_bonus(self):
        g, t = make_fight_game("koi")
        for i in range(FIGHT["传说"][0]):
            g.press(t + 0.1 + i * 0.1, "L" if i % 2 == 0 else "R")
        self.assertEqual(g.state, "caught")
        self.assertTrue(g.caught["fought"])
        self.assertEqual(g.caught["fish"].id, "koi")
        self.assertIn("legend", g.store["achievements"])

    def test_same_button_twice_not_counted(self):
        g, t = make_fight_game("koi")
        g.press(t + 0.1, "L")
        g.press(t + 0.2, "L")  # 同键连点不计数
        g.press(t + 0.3, "L")
        self.assertEqual(g.fight_hits, 1)
        self.assertEqual(g.state, "fight")

    def test_fight_timeout_is_miss(self):
        g, t = make_fight_game("koi")
        g.tick(t + FIGHT["传说"][1] + 0.2)
        self.assertEqual(g.state, "miss")
        self.assertEqual(g.streak, 0)
        self.assertEqual(g.stats["miss"], 1)


class BuildResultTest(unittest.TestCase):
    def test_clean_build_adds_performance_and_lucky_casts(self):
        g = make_game()
        base = dict((f.id, w) for f, w in g.pool())
        g.apply_build_result({"kind": "clean", "performance": 25, "fixed": 4}, 0.0)
        boosted = dict((f.id, w) for f, w in g.pool())
        self.assertEqual(g.store["performance"], 25)
        self.assertEqual(g.store["build_stats"]["succeeded"], 1)
        self.assertEqual(boosted["koi"], base["koi"] * 5)
        g.press(0.0)
        g.release(0.1)
        self.assertEqual(g.store["effects"]["lucky_casts"], 2)

    def test_warning_build_extends_next_fight(self):
        g = make_game()
        g.apply_build_result({"kind": "warnings", "performance": 12, "fixed": 2}, 0.0)
        g.pool = lambda: [(FISH["koi"], 1.0)]
        g.press(0.0)
        g.release(0.1)
        t = drive_to_bite(g, 0.1)
        g.press(t + 0.05)
        self.assertEqual(g.state, "fight")
        self.assertEqual(g.fight_total, FIGHT["传说"][1] + 2)
        self.assertEqual(g.store["effects"]["qte_bonus"], 0)

    def test_failed_build_boosts_boot_for_three_casts(self):
        g = make_game()
        base = dict((f.id, w) for f, w in g.pool())
        g.apply_build_result({"kind": "failed", "performance": 3, "fixed": 0}, 0.0)
        boosted = dict((f.id, w) for f, w in g.pool())
        self.assertEqual(boosted["boot"], base["boot"] * 12)
        self.assertEqual(g.store["effects"]["boot_casts"], 3)
        self.assertEqual(g.store["build_stats"]["failed"], 1)

    def test_code_fish_uses_normal_dex_and_achievement(self):
        g = make_game()
        g.catch_code_fish(0.0)
        self.assertEqual(g.state, "caught")
        self.assertEqual(g.caught["fish"].id, "codefish")
        self.assertIn("codefish", g.store["dex"])
        self.assertIn("code", g.store["achievements"])
        self.assertNotIn("codefish", [f.id for f, _ in g.pool()])  # 不进入普通鱼池


class PauseTest(unittest.TestCase):
    def test_pause_freezes_and_resume_shifts(self):
        g = make_game()
        g.press(0.0)
        g.release(0.1)
        weather_before = g.weather_until
        g.pause(0.2)
        g.tick(50.0)  # 暂停中 tick 完全冻结
        self.assertEqual(g.state, "waiting")
        g.resume(60.0)
        self.assertAlmostEqual(g.weather_until, weather_before + 59.8)
        t = drive_to_bite(g, 60.0)  # 恢复后正常咬钩
        self.assertEqual(g.state, "bite")


if __name__ == "__main__":
    unittest.main()
