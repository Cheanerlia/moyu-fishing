"""全局老板键与可交互的编译窗口。

热键用 Windows 原生 RegisterHotKey（ctypes，零第三方依赖）：
- 系统把 WM_HOTKEY 投递进 Qt 事件循环，QAbstractNativeEventFilter 拦截，
  回调直接运行在 GUI 主线程，无需跨线程信号。
- RegisterHotKey 是正规系统热键，不做键盘钩子；修复按键只在窗口有焦点时生效。
- 钓鱼暂停由 MainWindow 负责，编译小游戏由独立的 BuildGame 状态机负责。
- 所有编译日志本地生成，不读取真实项目；Esc 直接退出整个程序。
"""
import ctypes
import ctypes.wintypes as wt
import random
import time

from PyQt5.QtCore import QAbstractNativeEventFilter, Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter
from PyQt5.QtWidgets import QApplication, QWidget

from .build_game import BuildGame

HOTKEY = "Ctrl+Alt+B"
HOTKEY_ID = 0xF150  # 任意全局唯一 ID
WM_HOTKEY = 0x0312
MOD_ALT, MOD_CONTROL, MOD_NOREPEAT = 0x0001, 0x0002, 0x4000

user32 = ctypes.windll.user32


class _MSG(ctypes.Structure):
    _fields_ = [("hwnd", wt.HWND), ("message", wt.UINT),
                ("wParam", ctypes.c_size_t), ("lParam", ctypes.c_ssize_t),
                ("time", wt.DWORD), ("pt", wt.POINT)]


class _HotkeyFilter(QAbstractNativeEventFilter):
    """注意：QAbstractNativeEventFilter 不是 QObject，不能用 pyqtSignal，直接持回调。"""

    def __init__(self, callback):
        super().__init__()
        self._callback = callback

    def nativeEventFilter(self, eventType, message):  # PyQt5 方法名，不是 nativeEvent
        if eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            msg = _MSG.from_address(int(message))
            if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                self._callback()  # 在 GUI 主线程执行，无需跨线程信号
                return True, 0
        return False, 0


def install_hotkey(window, callback):
    """为指定窗口注册 Ctrl+Alt+B，成功返回过滤器对象（调用方需保活），失败返回 None。"""
    hwnd = int(window.winId())
    try:
        if not user32.RegisterHotKey(hwnd, HOTKEY_ID,
                                     MOD_CONTROL | MOD_ALT | MOD_NOREPEAT, ord("B")):
            return None
        filt = _HotkeyFilter(callback)
        QApplication.instance().installNativeEventFilter(filt)
        return filt
    except Exception:
        user32.UnregisterHotKey(hwnd, HOTKEY_ID)  # 失败清理，避免热键泄漏
        return None


def uninstall_hotkey(window, filt):
    try:
        user32.UnregisterHotKey(int(window.winId()), HOTKEY_ID)
        if filt is not None:
            QApplication.instance().removeNativeEventFilter(filt)
    except Exception:
        pass


class BossScreen(QWidget):
    """外观是编译终端，实际可修警告、解决冲突并捕获隐藏代码鱼。"""

    exit_requested = pyqtSignal()
    build_completed = pyqtSignal(dict)
    code_fish_caught = pyqtSignal()

    ISSUE_HINTS = {
        "U": "U  clean unused variable",
        "S": "S  insert missing semicolon",
        "N": "N  add null guard",
        "M": "alternate Left / Right to resolve merge conflict",
    }

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MSBuild Console")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setFocusPolicy(Qt.StrongFocus)
        self.build = BuildGame(random.Random())
        timer = QTimer(self)
        timer.timeout.connect(self.tick)
        timer.start(120)

    @property
    def lines(self):
        return self.build.lines

    @property
    def progress(self):
        return self.build.progress

    def _dispatch(self, events):
        for name, payload in events:
            if name == "build_result":
                self.build_completed.emit(payload)
            elif name == "code_fish":
                self.code_fish_caught.emit()

    def tick(self):
        if not self.isVisible():
            return
        self._dispatch(self.build.tick(time.monotonic()))
        self.update()

    def showFullScreen(self):
        self.build.resume(time.monotonic())
        super().showFullScreen()
        self.setFocus()

    def hideEvent(self, e):
        self.build.pause(time.monotonic())
        super().hideEvent(e)

    def paintEvent(self, _):
        p = QPainter(self)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor("#0c0c0c"))
        p.setFont(QFont("Consolas", 11))
        rows = (h - 110) // 20
        for i, line in enumerate(self.lines[-rows:]):
            if "><>" in line:
                color = "#69f0ae"
            elif "error" in line or "FAILED" in line:
                color = "#f48771"
            elif "warning" in line:
                color = "#e8c07a"
            else:
                color = "#9cdcfe" if "%" in line else "#d4d4d4"
            p.setPen(QColor(color))
            p.drawText(20, 30 + i * 20, line)

        if self.build.code_fish_active:
            p.setPen(QColor("#69f0ae"))
            p.drawText(20, h - 72, "><>  optional symbol 'weekend'  [F] fetch")
        elif self.build.active:
            p.setPen(QColor("#e8c07a"))
            hint = self.ISSUE_HINTS[self.build.active["kind"]]
            p.drawText(20, h - 72, "pending: " + hint)
        p.setPen(QColor("#a0a0a0"))
        p.drawText(20, h - 48,
                   "U clean | S semicolon | N null guard | Left/Right merge | F fetch | Esc exit")
        p.setPen(Qt.white)
        p.setFont(QFont("Consolas", 12))
        p.drawText(20, h - 25,
                   f"[{'=' * (int(self.progress) // 4):<25}] {int(self.progress)}%")

    def keyPressEvent(self, e):
        if e.isAutoRepeat():
            return
        if e.key() == Qt.Key_Escape:
            self.exit_requested.emit()
            return
        keys = {Qt.Key_U: "U", Qt.Key_S: "S", Qt.Key_N: "N", Qt.Key_F: "F",
                Qt.Key_Left: "L", Qt.Key_Right: "R"}
        key = keys.get(e.key())
        if key:
            self._dispatch(self.build.press(key, time.monotonic()))
            self.update()
