"""全局老板键：Ctrl+Alt+B 呼出全屏假编译界面，再按恢复游戏。

热键用 Windows 原生 RegisterHotKey（ctypes，零第三方依赖）：
- 系统把 WM_HOTKEY 投递进 Qt 事件循环，QAbstractNativeEventFilter 拦截，
  回调直接运行在 GUI 主线程，无需跨线程信号。
- RegisterHotKey 是正规系统热键，不做键盘钩子，比 keyboard 库更轻量。
- 伪装界面是纯编译日志，不出现任何游戏相关文字，Esc 直接退出整个程序。
- 热键注册失败（如被其他程序占用）时静默禁用，不影响游戏本体。
"""
import ctypes
import ctypes.wintypes as wt
import random

from PyQt5.QtCore import QAbstractNativeEventFilter, Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter
from PyQt5.QtWidgets import QApplication, QWidget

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


FILES = ["main.c", "bms_core.c", "can_drv.c", "soc_est.c", "uds_diag.c",
         "app_task.c", "pwm_out.c", "ntc_temp.c", "relay_ctrl.c", "eeprom.c"]


def make_line(progress, rng):
    f, r = rng.choice(FILES), rng.random()
    if r < 0.6:
        return f"arm-none-eabi-gcc -c -O2 -mcpu=cortex-m4 {f} -o build/{f[:-2]}.o"
    if r < 0.8:
        return f"{f}:{rng.randint(20, 900)}:21: warning: unused variable 'tmp' [-Wunused-variable]"
    if r < 0.95:
        return f"[{int(progress):3d}%] Building C object CMakeFiles/app.dir/{f}.obj"
    return "arm-none-eabi-ld -T stm32f407.ld build/*.o -o app.elf"


class BossScreen(QWidget):
    """全屏假编译窗口。显示/隐藏由主窗口控制，自身只负责滚动日志。"""

    exit_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MSBuild Console")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setFocusPolicy(Qt.StrongFocus)
        self.lines = []
        self.progress = 0.0
        self.rng = random.Random()
        timer = QTimer(self)
        timer.timeout.connect(self.tick)
        timer.start(120)

    def tick(self):
        if not self.isVisible():
            return
        self.lines += [make_line(self.progress, self.rng)
                       for _ in range(self.rng.randint(1, 3))]
        self.lines = self.lines[-500:]
        self.progress += self.rng.uniform(0.05, 0.4)
        if self.progress >= 100:
            self.lines += ["Linking app.elf ...",
                           "Build succeeded. 0 Error(s), 3 Warning(s)", ""]
            self.progress = 0
        self.update()

    def showFullScreen(self):
        super().showFullScreen()
        self.setFocus()

    def paintEvent(self, _):
        p = QPainter(self)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor("#0c0c0c"))
        p.setFont(QFont("Consolas", 11))
        rows = (h - 60) // 20
        for i, line in enumerate(self.lines[-rows:]):
            color = "#e8c07a" if "warning" in line else "#9cdcfe" if "%" in line else "#d4d4d4"
            p.setPen(QColor(color))
            p.drawText(20, 30 + i * 20, line)
        p.setPen(Qt.white)
        p.setFont(QFont("Consolas", 12))
        p.drawText(20, h - 25,
                   f"[{'=' * (int(self.progress) // 4):<25}] {int(self.progress)}%")

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.exit_requested.emit()
