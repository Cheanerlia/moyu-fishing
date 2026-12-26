"""编译小游戏状态机测试；不需要 PyQt。"""
import random
import unittest

from moyu.build_game import BuildGame, REWARDS


def make_build():
    return BuildGame(rng=random.Random(42))


def drive_until(build, predicate, start=0.0, limit=100.0):
    t = start
    while not predicate():
        t += 0.2
        events = build.tick(t)
        if events:
            return t, events
        if t > limit:
            raise AssertionError("编译状态机未在预期时间内推进")
    return t, []


class BuildFlowTest(unittest.TestCase):
    def test_clean_build_rewards_performance(self):
        b = make_build()
        b.next_issue = 101
        b.code_fish_at = 101
        t, events = drive_until(b, lambda: b.state == "finished")
        self.assertEqual(events[0][0], "build_result")
        result = events[0][1]
        self.assertEqual(result["kind"], "clean")
        self.assertEqual(result["performance"], REWARDS["clean"])
        self.assertEqual(b.progress, 100)
        b.tick(t + 3.1)  # 结算展示后自动开始下一场
        self.assertEqual(b.state, "running")
        self.assertLess(b.progress, 1)

    def test_single_key_issue_resolution(self):
        b = make_build()
        self.assertTrue(b.spawn_issue("U", 0.0))
        self.assertFalse(b.spawn_issue("S", 0.0))  # 同时只处理一个问题
        b.press("U", 0.1)
        self.assertIsNone(b.active)
        self.assertEqual(b.fixed, 1)

    def test_wrong_key_turns_result_into_warnings(self):
        b = make_build()
        b.spawn_issue("U", 0.0)
        b.press("S", 0.1)
        self.assertEqual(b.mistakes, 1)
        b.press("U", 0.2)
        b.next_issue = 101
        b.code_fish_at = 101
        _, events = drive_until(b, lambda: b.state == "finished", start=0.2)
        self.assertEqual(events[0][1]["kind"], "warnings")
        self.assertEqual(events[0][1]["performance"], REWARDS["warnings"])

    def test_merge_requires_alternating_arrows(self):
        b = make_build()
        b.spawn_issue("M", 0.0)
        for key in ("L", "L", "R", "U", "L"):
            b.press(key, 0.1)
        self.assertEqual(b.active["hits"], 3)
        self.assertEqual(b.mistakes, 1)  # U 不是方向键
        b.press("R", 0.2)
        self.assertIsNone(b.active)
        self.assertEqual(b.fixed, 1)

    def test_three_expired_issues_fail_build(self):
        b = make_build()
        result = None
        for i in range(3):
            t = i * 7.0
            self.assertTrue(b.spawn_issue("U", t))
            events = b.tick(t + 6.1)
            if events:
                result = events[0][1]
        self.assertEqual(result["kind"], "failed")
        self.assertEqual(result["performance"], REWARDS["failed"])
        self.assertEqual(result["missed"], 3)


class CodeFishTest(unittest.TestCase):
    def test_code_fish_can_be_caught_once(self):
        b = make_build()
        b.code_fish_at = 0
        b.tick(0.0)
        self.assertTrue(b.code_fish_active)
        events = b.press("F", 0.1)
        self.assertEqual(events, [("code_fish", None)])
        self.assertFalse(b.code_fish_active)
        self.assertEqual(b.press("F", 0.2), [])

    def test_code_fish_expires(self):
        b = make_build()
        b.code_fish_at = 0
        b.tick(0.0)
        b.tick(b.FISH_SECONDS + 0.1)
        self.assertFalse(b.code_fish_active)
        self.assertEqual(b.press("F", b.FISH_SECONDS + 0.2), [])

    def test_pause_shifts_interaction_deadlines(self):
        b = make_build()
        b.spawn_issue("U", 0.0)
        b.pause(0.1)
        b.tick(50.0)
        self.assertIsNotNone(b.active)
        b.resume(60.0)
        b.press("U", 60.1)
        self.assertIsNone(b.active)


if __name__ == "__main__":
    unittest.main()
