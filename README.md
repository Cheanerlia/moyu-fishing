# 🎣 工位钓鱼 · MoyuFishing

> 上班摸鱼？那就**真的摸鱼**。🐟
> Slack off for real — a fullscreen fishing game with a one-key "I'm compiling" disguise.

[![Release](https://img.shields.io/badge/Release-v1.1.0-blue.svg)](https://github.com/Cheanerlia/moyu-fishing/releases/tag/v1.1.0)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6.svg)](https://www.microsoft.com/windows)
[![Made with PyQt5](https://img.shields.io/badge/Made%20with-PyQt5-41CD52.svg)](https://www.riverbankcomputing.com/software/pyqt/)
[![Download](https://img.shields.io/badge/Download-EXE%20%E5%85%8D%E5%AE%89%E8%A3%85-brightgreen.svg)](https://github.com/Cheanerlia/moyu-fishing/releases/latest)

**[⬇️ 下载单文件 EXE，双击即玩（无需 Python 环境）](https://github.com/Cheanerlia/moyu-fishing/releases/latest)**

蓄力甩竿 → 放空等待 → 鱼漂猛沉的瞬间提竿。史诗/传说大鱼还要**左右键交替拉扯收线**。
老板来了？`Ctrl+Alt+B`，屏幕**一秒变成 gcc 编译现场**，再按一下接着钓——鱼还在原地等你。
v1.1 起，编译窗口也可以交互：修复警告、解决合并冲突，还能捕获隐藏的代码鱼。

## 实机预览

![工位钓鱼实机演示：甩竿、拉扯 QTE、编译互动、代码鱼与老板键恢复](docs/assets/demo.gif)

> 真实 EXE 运行录制，使用独立演示存档，不影响玩家正式进度。

<details>
<summary><b>📸 查看高清截图：钓鱼 / QTE / 渔具店 / 编译互动 / 代码鱼</b></summary>

| 🎣 钓鱼与天气 | ⚔️ 大鱼拉扯 QTE |
|---|---|
| ![雨天钓鱼主界面](docs/assets/gameplay.png) | ![史诗鲸鱼拉扯 QTE](docs/assets/qte.png) |

| 🛒 渔具店与成就 | 🕵️ 老板键伪装 |
|---|---|
| ![渔具店与成就墙](docs/assets/shop.png) | ![编译窗口中的修复操作与代码鱼](docs/assets/boss-key.png) |

**💾 捕获代码鱼后返回钓鱼：绩效、图鉴与 QTE 加成同步生效**

![代码鱼钓获结算与编译奖励](docs/assets/code-fish.png)

</details>

### 功能特点 / Features

- 🐟 **21 种鱼 + 梗图鉴**：20 种常规鱼与 1 种隐藏代码鱼，每种鱼都有尺寸纪录等你破
- 🌦️ **天气昼夜轮换**：雨天锦鲤活跃、深夜蹲星空鱼，每 120 秒换一片天
- ⚔️ **大鱼拉扯 QTE**：传说鱼 6 秒 12 次左右交替点击，成功金币 +20%
- 🕵️ **全局老板键**：原生 RegisterHotKey，无键盘钩子；伪装期间钓鱼计时全冻结
- 💻 **可交互编译窗口**：U/S/N 修问题、方向键解冲突、F 捕获代码鱼
- 🔄 **双面工位联动**：编译结果产出绩效，并影响后续鱼池或拉扯时间
- 🎣 **成长经济**：金币 → 4 根鱼竿 → 3 个钓场，从公司喷泉一路钓到远海码头
- 📦 **开箱即玩**：单文件 EXE · 纯本地零联网 · 存档永久保留
- ✅ **工程质量**：33 个单元 / 离屏 UI 测试，核心逻辑零 GUI 依赖，原子存档防损坏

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
   （arm-none-eabi-gcc 日志滚动，无任何游戏面板），再按一次恢复。
   **伪装期间钓鱼计时完全冻结**，恢复后接着等咬钩，不会跑鱼。
   伪装界面中按 `Esc` 直接退出整个程序（自动存档）。
9. **双面工位（v1.1）**：编译窗口中按 `U` / `S` / `N` 修复对应问题，
   合并冲突用左右方向键交替处理。绿色 `><>` 代码鱼出现时按 `F` 捕获，
   返回钓鱼后进入图鉴。构建结果还会产出绩效与一次性钓鱼加成。

### 操作

| 操作 | 效果 |
|---|---|
| 按住 / 松开左键 | 蓄力 / 甩竿 |
| 鱼漂下沉时点击左键 | 提竿 |
| 拉扯时左右键交替点击 | 收线（史诗/传说鱼） |
| `1` `2` `3` | 切换钓场；未解锁时自动扣金币解锁 |
| `U` | 打开 / 关闭渔具店与成就墙 |
| 商店内 `1`~`4` | 购买 / 装备鱼竿 |
| `Ctrl+Alt+B` | 全局老板键：编译界面 ⇄ 游戏 |
| 编译窗口 `U` `S` `N` | 清理未用变量 / 补分号 / 添加空指针保护 |
| 编译窗口 `←` `→` | 交替按键解决合并冲突 |
| 编译窗口 `F` | 捕获出现的 ASCII 代码鱼 |
| `Esc` | 关闭商店；否则退出游戏（自动存档）；伪装界面中为退出程序 |

老板键基于 Windows 原生 `RegisterHotKey`（ctypes 实现，无键盘钩子、无额外依赖），
热键被其他程序占用时静默禁用，不影响游戏。修复按键只在编译窗口获得焦点时生效。

| 构建结果 | 绩效 | 返回钓鱼后的效果 |
|---|---:|---|
| 无失误完成 | +25 | 下 3 竿传说鱼权重 ×5 |
| 有警告完成 | +12 | 下一次拉扯 QTE 时间 +2 秒 |
| 漏修 3 个问题，构建失败 | +3 | 下 3 竿旧靴子权重 ×12 |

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
  暂停恢复时间平移、天气限定鱼池、鱼竿加成、商店与解锁、天气轮换、编译结果联动与代码鱼。
- `tests/test_build_game.py`：编译状态机、问题修复、方向键交替、超时失败、代码鱼与暂停恢复。
- `tests/test_save.py`：存档往返、损坏回退、默认值隔离、v1.0 存档升级。
- `tests/test_ui_smoke.py`：离屏（offscreen）创建真实窗口、跑帧、模拟操作、
  老板键切换、编译交互联动与落盘；未装 PyQt5 自动跳过，不会弹出窗口。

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
│   ├── data.py          # 静态数据：21 种鱼（含隐藏鱼）、3 钓场、4 鱼竿、9 成就
│   ├── save.py          # JSON 存档：原子写入、损坏回退、旧版字段升级
│   ├── game.py          # 钓鱼状态机（含拉扯 QTE、编译结果联动），不依赖 PyQt
│   ├── build_game.py    # 编译小游戏状态机，不依赖 PyQt，可单测
│   ├── boss.py          # 老板键：RegisterHotKey + 可交互编译全屏窗口
│   └── ui.py            # 全屏窗口：场景绘制、输入转发、帧驱动
├── tests/               # unittest，含离屏 UI 冒烟测试
├── docs/                # 设计文档与实机 GIF / 截图
├── requirements.txt
├── run.cmd              # 双击运行
├── build.ps1            # 测试 + PyInstaller 打包
└── LICENSE              # MIT
```

## 存档与日志

- 存档：`%APPDATA%\MoyuFishing\save.json`（图鉴、金币、鱼竿、成就、统计、绩效与构建效果）。
  v1.0 存档会自动补齐 v1.1 新字段，不清空原有进度。
  可用环境变量 `MOYU_FISH_HOME` 改到别的目录（便携/测试用）。
- 日志：未捕获异常写入 `%TEMP%\MoyuFishing\error.log`。
- 完全本地运行，不联网、不读取游戏外的任何文件。

## 许可证

[MIT](LICENSE)
