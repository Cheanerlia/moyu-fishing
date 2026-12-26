"""PyQt5 全屏窗口：场景绘制、输入转发、帧驱动、定期落盘。

所有游戏判定都在 game.Game 里，本文件只负责"画"和"传话"。
"""
import math
import random
import time

from PyQt5.QtCore import Qt, QTimer, QRectF, QPointF
from PyQt5.QtGui import (QBrush, QColor, QFont, QLinearGradient, QPainter,
                         QPen, QPolygonF)
from PyQt5.QtWidgets import QWidget

from . import boss as boss_mod
from . import save as save_mod
from .data import ACHIEVEMENTS, FISH, RARITY_COLOR, RODS, SPOTS
from .game import FIGHT, Game

SKY = {  # 天气 -> (天空上色, 天空下色)
    "晴": ("#2c5d8a", "#7fb6c9"),
    "雨": ("#2a3542", "#4a5a6a"),
    "雪": ("#5a6a7a", "#9aa8b5"),
    "夜": ("#060d24", "#12263f"),
}


class MainWindow(QWidget):
    def __init__(self, enable_hotkey=True):
        super().__init__()
        self.setWindowTitle("工位钓鱼 MoyuFishing")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.game = Game(save_mod.load())
        self.bob = None            # 鱼漂位置，甩竿时确定
        self.rng = random.Random()
        self.drops = []            # 雨/雪粒子 [x, y, 速度]
        self.stars = [(self.rng.random(), self.rng.random() * 0.5) for _ in range(120)]
        self.boss_active = False
        self.boss_screen = boss_mod.BossScreen()
        self.boss_screen.exit_requested.connect(self.close)
        self.boss_screen.build_completed.connect(self._build_completed)
        self.boss_screen.code_fish_caught.connect(self._code_fish_caught)
        self._hotkey = None
        if enable_hotkey:
            # RegisterHotKey 走 Qt 事件循环，回调直接在 GUI 主线程执行
            self._hotkey = boss_mod.install_hotkey(self, self.toggle_boss)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.on_frame)
        self.timer.start(30)
        self.setFocusPolicy(Qt.StrongFocus)
        self.showFullScreen()
        self.water_y = int(self.height() * 0.58)
        self.setFocus()

    # ---------- 帧驱动 ----------

    def on_frame(self):
        if self.boss_active:
            return  # 老板键伪装中：游戏计时与绘制全冻结
        self.game.tick(time.monotonic())
        if self.game.dirty:
            save_mod.save(self.game.store)
            self.game.dirty = False
        self._weather_particles()
        self.update()

    def _weather_particles(self):
        weather = self.game.weather
        if weather not in ("雨", "雪"):
            self.drops = []
            return
        target = 140 if weather == "雨" else 90
        while len(self.drops) < target:
            speed = self.rng.uniform(9, 16) if weather == "雨" else self.rng.uniform(1, 3)
            self.drops.append([self.rng.uniform(0, self.width()),
                               self.rng.uniform(0, self.height()), speed])
        for d in self.drops:
            d[1] += d[2]
            if weather == "雪":
                d[0] += math.sin(d[1] * 0.02) * 0.6
            if d[1] > self.height():
                d[1], d[0] = -10, self.rng.uniform(0, self.width())

    # ---------- 输入 ----------

    def _build_completed(self, result):
        self.game.apply_build_result(result, time.monotonic())

    def _code_fish_caught(self):
        self.game.catch_code_fish(time.monotonic())

    def toggle_boss(self):
        """Ctrl+Alt+B：游戏 <-> 假编译界面。暂停期间游戏时间平移补偿。"""
        now = time.monotonic()
        if not self.boss_active:
            self.boss_active = True
            self.game.pause(now)
            self.hide()
            self.boss_screen.showFullScreen()
        else:
            self.boss_active = False
            self.boss_screen.hide()
            self.game.resume(now)
            self.show()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.game.press(time.monotonic(), "L")
        elif e.button() == Qt.RightButton:
            self.game.press(time.monotonic(), "R")  # 拉扯 QTE 用

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        self.game.release(time.monotonic())
        if self.game.state == "waiting":  # 刚甩竿，按蓄力决定漂的落点
            self.bob = QPointF(self.rng.uniform(self.width() * 0.32, self.width() * 0.66),
                               self.water_y + 40 + self.game.power * 60)

    def keyPressEvent(self, e):
        k = e.key()
        if k == Qt.Key_Escape:
            if self.game.shop_open:
                self.game.shop_open = False
            else:
                self.close()
        elif k == Qt.Key_U:
            self.game.shop_open = not self.game.shop_open
        elif k in (Qt.Key_1, Qt.Key_2, Qt.Key_3, Qt.Key_4):
            idx = k - Qt.Key_1
            if self.game.shop_open:
                self.game.buy_rod(idx, time.monotonic())
            elif idx < len(SPOTS):
                self.game.switch_spot(idx, time.monotonic())
                self.bob = None

    def closeEvent(self, e):
        save_mod.save(self.game.store)
        boss_mod.uninstall_hotkey(self, self._hotkey)
        self.boss_screen.close()
        super().closeEvent(e)

    # ---------- 绘制 ----------

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        self._sky(p)
        self._water(p)
        self._rod(p)
        self._cards(p)
        if self.game.state == "fight":
            self._fight(p)
        self._hud(p)
        self._dex(p)
        self._notices(p)
        if self.game.shop_open:
            self._shop(p)

    def _sky(self, p):
        top, bottom = SKY[self.game.weather]
        g = QLinearGradient(0, 0, 0, self.water_y)
        g.setColorAt(0, QColor(top))
        g.setColorAt(1, QColor(bottom))
        p.fillRect(QRectF(0, 0, self.width(), self.water_y), QBrush(g))
        if self.game.weather == "夜":
            p.setPen(Qt.NoPen)
            for i, (sx, sy) in enumerate(self.stars):
                alpha = int(150 + 80 * math.sin(time.monotonic() * 2 + i))
                p.setBrush(QColor(255, 255, 255, alpha))
                p.drawEllipse(QPointF(sx * self.width(), sy * self.height()), 1.5, 1.5)
            p.setBrush(QColor("#f5f3ce"))
            p.drawEllipse(QPointF(self.width() * 0.8, 90), 34, 34)
            p.setBrush(QColor(SKY["夜"][0]))  # 月牙
            p.drawEllipse(QPointF(self.width() * 0.8 + 14, 82), 30, 30)
        elif self.game.weather == "雨":
            p.setPen(QPen(QColor(200, 220, 240, 120), 1))
            for d in self.drops:
                p.drawLine(QPointF(d[0], d[1]), QPointF(d[0] - 2, d[1] + 12))
        elif self.game.weather == "雪":
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, 200))
            for d in self.drops:
                p.drawEllipse(QPointF(d[0], d[1]), 2.5, 2.5)

    def _water(self, p):
        color = QColor(self.game.spot.water)
        g = QLinearGradient(0, self.water_y, 0, self.height())
        g.setColorAt(0, color.lighter(110))
        g.setColorAt(1, color.darker(220))
        p.fillRect(QRectF(0, self.water_y, self.width(), self.height() - self.water_y), QBrush(g))
        p.setPen(QPen(QColor(255, 255, 255, 40), 2))
        t = time.monotonic()
        for i in range(6):  # 波纹
            y = self.water_y + 24 + i * 26
            pts = [QPointF(x, y + math.sin(x * 0.02 + t * 1.5 + i) * 3)
                   for x in range(0, self.width() + 40, 40)]
            p.drawPolyline(QPolygonF(pts))
        if self.game.spot_idx == 1:  # 芦苇荡
            p.setPen(QPen(QColor("#6d4c2f"), 4))
            for i in range(7):
                x = 30 + i * 22
                p.drawLine(x, self.water_y + 10, x + 6, self.water_y - 90 - (i % 3) * 20)
                p.setPen(QPen(QColor("#8d6e3f"), 8))
                p.drawLine(x + 6, self.water_y - 90 - (i % 3) * 20,
                           x + 7, self.water_y - 110 - (i % 3) * 20)
                p.setPen(QPen(QColor("#6d4c2f"), 4))
        elif self.game.spot_idx == 2:  # 码头木板
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#6b4a2c"))
            p.drawRect(QRectF(0, self.water_y - 16, 260, 22))
            p.setBrush(QColor("#573b22"))
            for i in range(6):
                p.drawRect(QRectF(12 + i * 44, self.water_y + 6, 12, 70))

    def _rod(self, p):
        tip = QPointF(240, self.water_y - 140)
        p.setPen(QPen(QColor("#a0764b"), 7))
        p.drawLine(QPointF(70, self.height() - 70), tip)
        p.setFont(QFont("Segoe UI Emoji", 44))
        p.setPen(Qt.white)
        p.drawText(24, self.height() - 60, "🧍")
        if self.game.state in ("waiting", "bite") and self.bob is not None:
            bite = self.game.state == "bite"
            sink = 22 if bite else 0
            shake = self.rng.uniform(-3, 3) if bite else 0
            bx, by = self.bob.x() + shake, self.bob.y() + sink
            p.setPen(QPen(QColor(255, 255, 255, 150), 1))
            p.drawLine(tip, QPointF(bx, by - 16))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#ff4444"))
            p.drawRect(QRectF(bx - 4, by - 16, 8, 12))
            p.setBrush(QColor("#eeeeee"))
            p.drawRect(QRectF(bx - 4, by - 4, 8, 12))
            if bite:
                p.setPen(QColor("#ff3333"))
                p.setFont(QFont("Arial", 60, QFont.Bold))
                p.drawText(int(bx) + 20, int(by) - 30, "!")
        elif self.game.state == "idle":
            p.setPen(QPen(QColor(255, 255, 255, 120), 1))
            p.drawLine(tip, QPointF(tip.x() + 30, self.water_y + 30))
        if self.game.state == "charging":  # 蓄力条
            cx = self.width() / 2 - 150
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, 60))
            p.drawRect(QRectF(cx, self.height() - 90, 300, 18))
            p.setBrush(QColor("#ffd54f"))
            p.drawRect(QRectF(cx, self.height() - 90, 300 * self.game.power, 18))
        tips = {"idle": "按住左键蓄力，松开甩竿", "charging": "松开甩竿！",
                "waiting": "等待鱼儿上钩……（放空也是一种修行）", "bite": "快！点击提竿！！"}
        if self.game.state in tips and not self.game.shop_open:
            p.setPen(Qt.white)
            p.setFont(QFont("Microsoft YaHei", 20))
            p.drawText(QRectF(0, self.water_y - 90, self.width(), 40),
                       Qt.AlignCenter, tips[self.game.state])

    def _cards(self, p):
        top = self.height() * 0.16
        if self.game.state == "caught" and self.game.caught:
            c = self.game.caught
            fish = c["fish"]
            p.setFont(QFont("Segoe UI Emoji", 64))
            p.drawText(QRectF(0, top, self.width(), 100), Qt.AlignCenter, fish.emoji)
            p.setPen(QColor(RARITY_COLOR[fish.rarity]))
            p.setFont(QFont("Microsoft YaHei", 28, QFont.Bold))
            p.drawText(QRectF(0, top + 100, self.width(), 44),
                       Qt.AlignCenter, f"【{fish.rarity}】{fish.name}")
            p.setPen(Qt.white)
            p.setFont(QFont("Microsoft YaHei", 16))
            record = "   🏅 新纪录！" if c["record"] else ""
            p.drawText(QRectF(0, top + 150, self.width(), 34), Qt.AlignCenter,
                       f"{c['size']}cm   +{c['coins']} 金币{record}")
            p.drawText(QRectF(0, top + 190, self.width(), 34), Qt.AlignCenter, fish.quip)
        elif self.game.state == "miss":
            p.setPen(QColor("#ff8888"))
            p.setFont(QFont("Microsoft YaHei", 24))
            p.drawText(QRectF(0, self.height() * 0.25, self.width(), 50),
                       Qt.AlignCenter, self.game.msg)

    def _hud(self, p):
        p.setPen(Qt.white)
        p.setFont(QFont("Microsoft YaHei", 13))
        remain = max(0, int(self.game.weather_until - time.monotonic()))
        p.drawText(20, 30, f"💰 {self.game.store['coins']}   🎣 {self.game.rod.name}"
                           f"   📍 {self.game.spot.name}   🌦 {self.game.weather}({remain}s)"
                           f"   🔥 连钓 {self.game.streak}   💻 绩效 {self.game.store['performance']}")
        s = self.game.stats
        p.setFont(QFont("Microsoft YaHei", 11))
        p.drawText(20, 54, f"甩竿 {s['casts']}   钓获 {s['caught']}   跑鱼 {s['miss']}"
                           f"   累计赚取 {s['earned']}")
        effects = self.game.store["effects"]
        labels = []
        if effects["lucky_casts"]:
            labels.append(f"✨ 传说加成 {effects['lucky_casts']} 竿")
        if effects["qte_bonus"]:
            labels.append("⚔ 下次拉扯 +2 秒")
        if effects["boot_casts"]:
            labels.append(f"🥾 旧靴子加成 {effects['boot_casts']} 竿")
        if labels:
            p.setPen(QColor("#ffd54f"))
            p.drawText(20, 76, "   ".join(labels))
        p.setPen(Qt.white)
        p.drawText(20, self.height() - 16,
                   "1/2/3 切换/解锁钓场    U 渔具店与成就    Ctrl+Alt+B 老板键    Esc 退出")

    def _fight(self, p):
        """拉扯 QTE：大鱼抖动 + 下一键提示 + 收线进度 + 剩余时间。"""
        g = self.game
        fish = g.hooked
        if fish is None:
            return
        w, top = self.width(), self.height() * 0.14
        shake = self.rng.uniform(-6, 6)
        p.setFont(QFont("Segoe UI Emoji", 64))
        p.drawText(QRectF(shake, top, w, 100), Qt.AlignCenter, fish.emoji)
        p.setPen(QColor(RARITY_COLOR[fish.rarity]))
        p.setFont(QFont("Microsoft YaHei", 24, QFont.Bold))
        p.drawText(QRectF(0, top + 100, w, 40), Qt.AlignCenter,
                   f"【{fish.rarity}】{fish.name} 正在挣扎！")
        p.setPen(Qt.white)
        p.setFont(QFont("Microsoft YaHei", 18))
        p.drawText(QRectF(0, top + 145, w, 34), Qt.AlignCenter, "鼠标左右键交替点击收线！")
        nxt = g.fight_next
        text = "任意一键开始收线" if nxt is None else (
            "下一键：⬅ 左键" if nxt == "L" else "下一键：右键 ➡")
        p.setPen(QColor("#ffd54f"))
        p.setFont(QFont("Microsoft YaHei", 22, QFont.Bold))
        p.drawText(QRectF(0, top + 185, w, 40), Qt.AlignCenter, text)
        cx = w / 2 - 200
        p.setPen(Qt.NoPen)  # 收线进度（绿）
        p.setBrush(QColor(255, 255, 255, 60))
        p.drawRect(QRectF(cx, top + 240, 400, 16))
        p.setBrush(QColor("#69f0ae"))
        p.drawRect(QRectF(cx, top + 240, 400 * g.fight_hits / g.fight_need, 16))
        left = max(0.0, g.fight_deadline - time.monotonic())  # 剩余时间（红）
        total = g.fight_total or FIGHT[fish.rarity][1]
        p.setBrush(QColor(255, 255, 255, 60))
        p.drawRect(QRectF(cx, top + 266, 400, 10))
        p.setBrush(QColor("#ff5555"))
        p.drawRect(QRectF(cx, top + 266, 400 * left / total, 10))
        p.setPen(Qt.white)
        p.setFont(QFont("Microsoft YaHei", 13))
        p.drawText(QRectF(cx, top + 286, 400, 24), Qt.AlignCenter,
                   f"收线 {g.fight_hits}/{g.fight_need}   剩余 {left:.1f}s   成功金币+20%")

    def _dex(self, p):
        entries = {}
        for fid, _ in self.game.spot.pool:
            entries[fid] = FISH[fid]  # 去重且保持顺序
        if "codefish" in self.game.store["dex"]:
            entries["codefish"] = FISH["codefish"]  # 隐藏鱼捕获后在各钓场图鉴可见
        x = self.width() - 290
        height = 66 + len(entries) * 26
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, 110))
        p.drawRoundedRect(QRectF(x - 14, 14, 292, height), 8, 8)
        p.setPen(Qt.white)
        p.setFont(QFont("Microsoft YaHei", 13, QFont.Bold))
        p.drawText(x, 42, f"图鉴 {len(self.game.store['dex'])}/{len(FISH)} · {self.game.spot.name}")
        p.setFont(QFont("Microsoft YaHei", 11))
        for row, (fid, fish) in enumerate(entries.items()):
            got = self.game.store["dex"].get(fid)
            y = 70 + row * 26
            if got:
                p.setPen(QColor(RARITY_COLOR[fish.rarity]))
                p.drawText(x, y, f"{fish.emoji} {fish.name} ×{got['n']}  最大{got['max']:.0f}cm")
            else:
                p.setPen(QColor(255, 255, 255, 70))
                p.drawText(x, y, "❔ ？？？")

    def _notices(self, p):
        p.setFont(QFont("Microsoft YaHei", 13))
        for i, (text, _) in enumerate(self.game.notices):
            y = 70 + i * 34
            w = p.fontMetrics().horizontalAdvance(text) + 30
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, 150))
            p.drawRoundedRect(QRectF(self.width() / 2 - w / 2, y, w, 28), 6, 6)
            p.setPen(Qt.white)
            p.drawText(QRectF(self.width() / 2 - w / 2, y, w, 28), Qt.AlignCenter, text)

    def _shop(self, p):
        w, h = self.width(), self.height()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, 170))
        p.drawRect(0, 0, w, h)
        box = QRectF(w / 2 - 360, h / 2 - 260, 720, 520)
        p.setBrush(QColor(24, 28, 36, 245))
        p.setPen(QPen(QColor("#4fc3f7"), 2))
        p.drawRoundedRect(box, 12, 12)
        x, y = int(box.x()) + 30, int(box.y()) + 44
        p.setPen(Qt.white)
        p.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        p.drawText(x, y, "渔具店（按 1~4 购买/装备）")
        p.setFont(QFont("Microsoft YaHei", 13))
        for i, rod in enumerate(RODS):
            y += 40
            owned = i in self.game.store["rods"]
            equipped = self.game.store["rod"] == i
            p.setPen(QColor("#ffd54f") if equipped else Qt.white)
            tag = "[已装备]" if equipped else ("[已拥有]" if owned else f"{rod.cost} 金币")
            p.drawText(x, y, f"{i+1}. {rod.name}  {tag}   等待×{rod.wait_mul}"
                             f"  窗口{rod.window}s  稀有+{int(rod.boost * 100)}%")
        y += 36
        p.setPen(QColor("#4fc3f7"))
        p.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        p.drawText(x, y, "成就墙")
        p.setFont(QFont("Microsoft YaHei", 12))
        for i, (aid, name, desc) in enumerate(ACHIEVEMENTS):
            got = aid in self.game.store["achievements"]
            p.setPen(Qt.white if got else QColor(255, 255, 255, 70))
            p.drawText(x + (i % 2) * 340, y + 34 + (i // 2) * 30,
                       ("🏆 " if got else "🔒 ") + f"{name}：{desc}")
        p.setPen(QColor(255, 255, 255, 150))
        p.drawText(x, int(box.bottom()) - 18, "U / Esc 关闭")
