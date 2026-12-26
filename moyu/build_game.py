"""编译窗口中的调试小游戏；与 PyQt 解耦，时间由外部注入。

钓鱼窗口暂停期间，这个状态机独立运行。所有日志均为本地随机生成，
不会读取真实源码、项目目录或任何游戏外文件。
"""
import random

FILES = ["main.c", "bms_core.c", "can_drv.c", "soc_est.c", "uds_diag.c",
         "app_task.c", "pwm_out.c", "ntc_temp.c", "relay_ctrl.c", "eeprom.c"]

ISSUES = {
    "U": "warning: unused variable 'tmp' [-Wunused-variable]  [U]",
    "S": "error: expected ';' after expression  [S]",
    "N": "warning: possible null pointer dereference  [N]",
    "M": "error: merge conflict in app_task.c  [alternate <- / ->]",
}
REWARDS = {"clean": 25, "warnings": 12, "failed": 3}


def make_line(progress, rng):
    """生成普通构建日志；需要交互的问题由 BuildGame 单独插入。"""
    f, r = rng.choice(FILES), rng.random()
    if r < 0.65:
        return f"arm-none-eabi-gcc -c -O2 -mcpu=cortex-m4 {f} -o build/{f[:-2]}.o"
    if r < 0.85:
        return f"[{int(progress):3d}%] Building C object CMakeFiles/app.dir/{f}.obj"
    if r < 0.95:
        return f"{f}:{rng.randint(20, 900)}:12: note: inline function declared here"
    return "arm-none-eabi-ld -T stm32f407.ld build/*.o -o app.elf"


class BuildGame:
    """一场构建的生命周期：修问题 -> 完成构建 -> 3 秒后自动开下一场。"""

    SPEED = 4.5                 # 无待处理问题时，每秒增加的进度
    ISSUE_SECONDS = 6.0         # 单个问题的修复窗口
    FISH_SECONDS = 4.0          # ASCII 代码鱼停留时间
    MERGE_HITS = 4              # 合并冲突需要交替按方向键的次数

    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.lines = []
        self._reset(0.0)
        self._last = None
        self._paused_at = None

    def _reset(self, now):
        self.state = "running"
        self.progress = 0.0
        self.active = None
        self.fixed = 0
        self.missed = 0
        self.mistakes = 0       # 按错键 + 漏修；影响最终构建评价
        self.next_issue = self.rng.uniform(6.0, 12.0)
        self.code_fish_spawned = False
        self.code_fish_active = False
        self.code_fish_deadline = 0.0
        self.code_fish_at = self.rng.uniform(25.0, 75.0)
        self.last_result = None
        self._result_until = 0.0
        self._last = now
        self.lines += ["Rebuild started: project app", ""]

    def pause(self, now):
        self._paused_at = now

    def resume(self, now):
        """隐藏期间不推进构建，并平移所有交互截止时间。"""
        if self._paused_at is not None:
            delta = now - self._paused_at
            if self.active:
                self.active["deadline"] += delta
            if self.code_fish_active:
                self.code_fish_deadline += delta
            if self.state == "finished":
                self._result_until += delta
            self._paused_at = None
        self._last = now

    def spawn_issue(self, kind, now):
        """生成一个可交互问题；测试也可直接指定问题类型。"""
        if self.state != "running" or self.active or kind not in ISSUES:
            return False
        f = self.rng.choice(FILES)
        line = f"{f}:{self.rng.randint(20, 900)}:21: {ISSUES[kind]}"
        self.lines.append(line)
        self.active = {"kind": kind, "deadline": now + self.ISSUE_SECONDS,
                       "hits": 0, "next": None}
        return True

    def _resolve(self):
        kind = self.active["kind"]
        self.fixed += 1
        self.active = None
        self.lines.append(f"Resolved {kind}: continuing build")
        self.next_issue = self.progress + self.rng.uniform(9.0, 15.0)

    def _finish(self, kind, now):
        self.state = "finished"
        self.active = None
        self.code_fish_active = False
        self._result_until = now + 3.0
        result = {"kind": kind, "performance": REWARDS[kind],
                  "fixed": self.fixed, "missed": self.missed,
                  "mistakes": self.mistakes}
        self.last_result = result
        self.lines.append("Linking app.elf ...")
        if kind == "clean":
            self.lines.append("Build succeeded. 0 Error(s), 0 Warning(s)")
        elif kind == "warnings":
            self.lines.append(f"Build succeeded. 0 Error(s), {self.missed} Warning(s)")
        else:
            self.lines.append(f"Build FAILED. {self.missed} Error(s)")
        return [("build_result", result)]

    def _spawn_code_fish(self, now):
        self.code_fish_spawned = True
        self.code_fish_active = True
        self.code_fish_deadline = now + self.FISH_SECONDS
        self.lines.append("          ><>     undefined reference to 'weekend'")

    def press(self, key, now):
        """处理 U/S/N、方向键和 F，返回需要交给钓鱼窗口的事件。"""
        if self.state != "running" or self._paused_at is not None:
            return []
        if key == "F":
            if not self.code_fish_active or now > self.code_fish_deadline:
                return []
            self.code_fish_active = False
            self.lines.append("Resolved symbol 'weekend' -> fish.o")
            return [("code_fish", None)]
        if not self.active or key not in ("U", "S", "N", "L", "R"):
            return []
        kind = self.active["kind"]
        if kind == "M":
            if key not in ("L", "R"):
                self.mistakes += 1
                return []
            expected = self.active["next"]
            if expected is not None and key != expected:
                return []  # 同方向连按不计数，也不额外惩罚
            self.active["hits"] += 1
            self.active["next"] = "R" if key == "L" else "L"
            if self.active["hits"] >= self.MERGE_HITS:
                self._resolve()
            return []
        if key == kind:
            self._resolve()
        else:
            self.mistakes += 1
        return []

    def tick(self, now):
        if self._paused_at is not None:
            return []
        if self._last is None:
            self._last = now
        dt = max(0.0, now - self._last)
        self._last = now
        if self.state == "finished":
            if now >= self._result_until:
                self._reset(now)
            return []

        self.lines += [make_line(self.progress, self.rng)
                       for _ in range(self.rng.randint(1, 2))]
        self.lines = self.lines[-500:]

        if not self.code_fish_spawned and self.progress >= self.code_fish_at:
            self._spawn_code_fish(now)
        if self.code_fish_active and now > self.code_fish_deadline:
            self.code_fish_active = False
            self.lines.append("note: optional symbol 'weekend' skipped")

        expired = False
        if self.active and now > self.active["deadline"]:
            self.missed += 1
            self.mistakes += 1
            self.active = None
            expired = True
            self.lines.append("warning: unresolved diagnostic; build continues")
            if self.missed >= 3:
                return self._finish("failed", now)
            self.next_issue = self.progress + self.rng.uniform(5.0, 9.0)

        if not self.active and not expired:
            self.progress = min(100.0, self.progress + dt * self.SPEED)
            if self.progress >= self.next_issue and self.progress < 100:
                self.spawn_issue(self.rng.choice(tuple(ISSUES)), now)
            elif self.progress >= 100:
                kind = "clean" if self.mistakes == 0 else "warnings"
                return self._finish(kind, now)
        return []
