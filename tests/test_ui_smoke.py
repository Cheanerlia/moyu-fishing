"""UI 冒烟测试：离屏（offscreen）创建真实窗口、跑帧、模拟操作、落盘。

未安装 PyQt5 时自动跳过；任何时候都不会弹出真实窗口。
"""
import os
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt5.QtWidgets import QApplication
    HAVE_QT = True
except ImportError:
    HAVE_QT = False


@unittest.skipUnless(HAVE_QT, "PyQt5 未安装，跳过 UI 冒烟测试")
class UiSmokeTest(unittest.TestCase):
    def test_window_boot_frames_and_save(self):
        from moyu import save as save_mod
        from moyu.ui import MainWindow

        tmp = tempfile.TemporaryDirectory()
        save_mod.config.SAVE_PATH = os.path.join(tmp.name, "save.json")
        try:
            app = QApplication.instance() or QApplication([])
            w = MainWindow(enable_hotkey=False)  # 测试不注册真实全局热键
            for _ in range(5):  # 跑几帧真实绘制（离屏）
                w.on_frame()
                app.processEvents()
            w.game.press(0.0)
            w.game.release(0.2)
            w.bob = None
            for _ in range(3):
                w.on_frame()
                app.processEvents()
            w.game.shop_open = True  # 商店面板也要能画
            w.on_frame()
            app.processEvents()
            w.game.shop_open = False
            w.game.hooked = None
            w.game.state = "fight"  # 拉扯 QTE 面板也要能画
            w.game.fight_need = 8
            w.on_frame()
            app.processEvents()
            w.close()  # closeEvent 落盘
            self.assertTrue(os.path.exists(save_mod.config.SAVE_PATH))
        finally:
            tmp.cleanup()

    def test_boss_toggle_pauses_game(self):
        from moyu import save as save_mod
        from moyu.ui import MainWindow

        tmp = tempfile.TemporaryDirectory()
        save_mod.config.SAVE_PATH = os.path.join(tmp.name, "save.json")
        try:
            app = QApplication.instance() or QApplication([])
            w = MainWindow(enable_hotkey=False)
            w.toggle_boss()  # 进入伪装
            self.assertTrue(w.boss_active)
            self.assertIsNotNone(w.game._paused_at)
            self.assertTrue(w.boss_screen.isVisible())
            self.assertFalse(w.isVisible())
            w.boss_screen.tick()  # 伪装界面滚日志、绘制
            app.processEvents()
            w.toggle_boss()  # 恢复游戏
            self.assertFalse(w.boss_active)
            self.assertIsNone(w.game._paused_at)
            self.assertFalse(w.boss_screen.isVisible())
            w.close()
        finally:
            tmp.cleanup()


    def test_boss_interactions_reach_fishing_game(self):
        from PyQt5.QtCore import QEvent, Qt
        from PyQt5.QtGui import QKeyEvent
        from moyu import save as save_mod
        from moyu.ui import MainWindow

        tmp = tempfile.TemporaryDirectory()
        save_mod.config.SAVE_PATH = os.path.join(tmp.name, "save.json")
        try:
            app = QApplication.instance() or QApplication([])
            w = MainWindow(enable_hotkey=False)
            w.toggle_boss()
            w.boss_screen.build.code_fish_at = 0
            w.boss_screen.tick()
            event = QKeyEvent(QEvent.KeyPress, Qt.Key_F, Qt.NoModifier)
            w.boss_screen.keyPressEvent(event)
            self.assertIn("codefish", w.game.store["dex"])
            self.assertIn("code", w.game.store["achievements"])
            w.boss_screen.build_completed.emit(
                {"kind": "clean", "performance": 25, "fixed": 3})
            self.assertEqual(w.game.store["performance"], 25)
            self.assertEqual(w.game.store["effects"]["lucky_casts"], 3)
            w.toggle_boss()
            app.processEvents()
            w.close()
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
