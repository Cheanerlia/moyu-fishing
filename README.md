# 🎣 工位钓鱼 · MoyuFishing

> 上班摸鱼？那就**真的摸鱼**。🐟
> Slack off for real — a fullscreen fishing game with a one-key "I'm compiling" disguise.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6.svg)](https://www.microsoft.com/windows)
[![Made with PyQt5](https://img.shields.io/badge/Made%20with-PyQt5-41CD52.svg)](https://www.riverbankcomputing.com/software/pyqt/)
[![Download](https://img.shields.io/badge/Download-EXE%20%E5%85%8D%E5%AE%89%E8%A3%85-brightgreen.svg)](https://github.com/Cheanerlia/moyu-fishing/releases/latest)

**[⬇️ 下载单文件 EXE，双击即玩（无需 Python 环境）](https://github.com/Cheanerlia/moyu-fishing/releases/latest)**

蓄力甩竿 → 放空等待 → 鱼漂猛沉的瞬间提竿。史诗/传说大鱼还要**左右键交替拉扯收线**。
老板来了？`Ctrl+Alt+B`，屏幕**一秒变成 gcc 编译现场**，再按一下接着钓——鱼还在原地等你。

## 实机预览

![工位钓鱼实机演示：甩竿、大鱼拉扯 QTE、老板键伪装与恢复](docs/assets/demo.gif)

> 真实 EXE 运行录制，使用独立演示存档，不影响玩家正式进度。

<details>
<summary><b>📸 查看高清截图：钓鱼 / 拉扯 QTE / 渔具店 / 老板键</b></summary>

| 🎣 钓鱼与天气 | ⚔️ 大鱼拉扯 QTE |
|---|---|
| ![雨天钓鱼主界面](docs/assets/gameplay.png) | ![史诗鲸鱼拉扯 QTE](docs/assets/qte.png) |

| 🛒 渔具店与成就 | 🕵️ 老板键伪装 |
|---|---|
| ![渔具店与成就墙](docs/assets/shop.png) | ![Ctrl+Alt+B 切换为假编译现场](docs/assets/boss-key.png) |

</details>

### Why you'll love it / 为什么上头

- 🐟 **20 种鱼 + 梗图鉴**：锦鲤、星空鱼，还有「👞 老板的皮鞋」「💰 年终奖」，每种鱼都有尺寸纪录等你破
- 🌦️ **天气昼夜轮换**：雨天锦鲤活跃、深夜蹲星空鱼，每 120 秒换一片天
- ⚔️ **大鱼拉扯 QTE**：传说鱼 6 秒 12 次左右交替点击，手心出汗的那种刺激，成功金币 +20%
- 🕵️ **全局老板键**：原生 RegisterHotKey，无键盘钩子；伪装期间游戏计时全冻结，绝不"回来鱼跑了"
- 🎣 **成长经济**：金币 → 4 根鱼竿 → 3 个钓场，从公司喷泉一路钓到远海码头
- 📦 **开箱即玩**：单文件 EXE · 纯本地零联网 · 存档永久保留
- ✅ **工程质量**：19 个单元 / 离屏 UI 测试，核心逻辑零 GUI 依赖，原子存档防损坏

Windows 10 / 11 · Python 3.9+ · PyQt5 · 纯本地无网络 · MIT

## 玩法

1. **按住左键蓄力，松开甩竿**。蓄力只决定鱼漂落点，不影响鱼获——放空才是本体。
2. 等待随机 2~7 秒（好鱼竿更快），鱼漂**猛地下沉并出现红色 "!"** 时，**点击左键提竿**。
   反应窗口只有 0.9 秒（好鱼竿更长），错过鱼就跑了，连钓清零。
3. 钓获结算：稀有度、尺寸、金币、梗文案。尺寸随机，打破自己的纪录会显示 **🏅 新纪录！**
4. 金币用来**解锁钓场**（按 1/2/3）和**购买鱼竿**（按 U 打开渔具店）。
5. 天气每 120 秒轮换（晴/雨/雪/夜），影响鱼池：锦鲤雨天活跃、鱿鱼夜晚活跃、
   **星空鱼只在夜晚出现**。夜钓有星空和月亮，雨天雪天有粒子特效。
6. 连续钓获有金币加成（每连钓 +2），跑鱼清零。成就自动解锁并弹出提示。
7. **拉扯 QTE**：史诗/传说大鱼上钩后进入收线阶段——**鼠标左右键严格交替点击**，
   史诗 4 秒内 8 次、传说 6 秒内 12 次。点错键不惩罚（只浪费时间），超时鱼挣脱。
   拉扯成功金币 **+20%**。普通/稀有鱼无此阶段，保持摸鱼节奏。
8. **老板键**：任何界面下按 `Ctrl+Alt+B`，游戏瞬间切换为全屏"假编译"窗口
   （arm-none-eabi-gcc 日志滚动，无任何游戏痕迹），再按一次恢复。
   **伪装期间游戏计时完全冻结**，恢复后接着等咬钩，不会跑鱼。
   伪装界面中按 `Esc` 直接退出整个程序（自动存档）。

### 操作

| 操作 | 效果 |
|---|---|
| 按住 / 松开左键 | 蓄力 / 甩竿 |
| 鱼漂下沉时点击左键 | 提竿 |
| 拉扯时左右键交替点击 | 收线（史诗/传说鱼） |
| `1` `2` `3` | 切换钓场；未解锁时自动扣金币解锁 |
| `U` | 打开 / 关闭渔具店与成就墙 |
| 商店内 `1`~`4` | 购买 / 装备鱼竿 |
| `Ctrl+Alt+B` | 全局老板键：假编译界面 ⇄ 游戏 |
| `Esc` | 关闭商店；否则退出游戏（自动存档）；伪装界面中为退出程序 |

老板键基于 Windows 原生 `RegisterHotKey`（ctypes 实现，无键盘钩子、无额外依赖），
热键被其他程序占用时静默禁用，不影响游戏。

### 数值一览

| 钓场 | 解锁 | 特色 |
|---|---|---|
| 公司喷泉 | 初始 | 小鲫鱼、热带鱼、👞皮鞋、🐉锦鲤 |
| 城郊芦苇荡 | 500 金币 | 大鲤鱼、水蛇、🗝️神秘钥匙 |
| 远海码头 | 3000 金币 | 鲨鱼、鲸鱼、✨星空鱼（仅夜晚） |

| 鱼竿 | 价格 | 等待倍率 | 反应窗口 | 史诗/传说权重 |
|---|---|---|---|---|
| 竹竿 | 初始 | ×1.00 | 0.9s | +0% |
| 玻璃钢竿 | 300 | ×0.85 | 1.1s | +30% |
| 碳素竿 | 1200 | ×0.70 | 1.3s | +80% |
| 金龙鱼竿 | 5000 | ×0.50 | 1.6s | +150% |

## 从源码运行

需要 Windows 10 / 11 和 Python 3.9+。推荐使用 [uv](https://docs.astral.sh/uv/)（与参考工程一致）：

```powershell
uv venv --managed-python --python 3.12 .venv
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
.\run.cmd
```

用系统 Python 也可以：

```powershell
pip install -r requirements.txt
python -X utf8 app.pyw
```

环境准备好后，双击 `run.cmd` 即可。全屏无边框，`Esc` 退出。

## 测试

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v
```

- `tests/test_game.py`：状态机全流程、跑鱼清零、拉扯 QTE（触发/交替判定/超时/加成）、
  暂停恢复时间平移、天气限定鱼池、鱼竿加成、商店与解锁、天气轮换。
- `tests/test_save.py`：存档往返、损坏回退、默认值隔离。
- `tests/test_ui_smoke.py`：离屏（offscreen）创建真实窗口、跑帧、模拟操作、
  老板键切换与伪装窗口、落盘；未装 PyQt5 自动跳过，不会弹出窗口。

## 构建单文件 EXE

在工程目录下执行（已验证）：

```powershell
uv pip install --python .\.venv\Scripts\python.exe pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name MoyuFishing app.pyw
```

产物：`dist\MoyuFishing.exe`（约 37 MB）。**单文件、免安装、免 Python 环境**，
双击即玩，可拷贝到任何 Windows 10/11 电脑。首次启动需解压到临时目录，约 2~5 秒出窗口；
exe 与源码运行共用同一份 `%APPDATA%\MoyuFishing\save.json` 存档。

也可以运行 `pwsh -File build.ps1`（先跑测试再打包，并输出 SHA256）。

## 目录结构

结构对齐 [desktop-icon-billiards](https://github.com/liuxiaogang-com/desktop-icon-billiards)：
入口 + 缩写包 + 测试 + 运行/构建脚本。

```
fish/
├── app.pyw              # 入口：异常日志、QApplication
├── moyu/                # 游戏包（摸鱼 = moyu）
│   ├── __init__.py      # 版本号
│   ├── config.py        # 存档/日志路径
│   ├── data.py          # 静态数据：20 种鱼、3 钓场、4 鱼竿、8 成就
│   ├── save.py          # JSON 存档：原子写入、损坏回退
│   ├── game.py          # 核心状态机（含拉扯 QTE、暂停恢复），不依赖 PyQt，可单测
│   ├── boss.py          # 老板键：RegisterHotKey 全局热键 + 假编译全屏窗口
│   └── ui.py            # 全屏窗口：场景绘制、输入转发、帧驱动
├── tests/               # unittest，含离屏 UI 冒烟测试
├── docs/DESIGN.md       # 深化设计文档
├── requirements.txt
├── run.cmd              # 双击运行
├── build.ps1            # 测试 + PyInstaller 打包
└── LICENSE              # MIT
```

## 存档与日志

- 存档：`%APPDATA%\MoyuFishing\save.json`（图鉴、金币、鱼竿、成就、统计）。
  可用环境变量 `MOYU_FISH_HOME` 改到别的目录（便携/测试用）。
- 日志：未捕获异常写入 `%TEMP%\MoyuFishing\error.log`。
- 完全本地运行，不联网、不读取游戏外的任何文件。

## 许可证

[MIT](LICENSE)
