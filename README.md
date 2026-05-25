# 鼠标选中翻译助手 · Mouse Selection Translator

[English](#english) | [中文](#chinese)

---

<a name="english"></a>
## English

A lightweight Windows utility that shows a floating **Translate** button near your cursor whenever you select text. One click translates it — no copy-paste, no switching windows.

### Features

- **Auto-detect text selection** — mouse drag, double-click, or manual `Ctrl+C` all trigger the floating button
- **One-click translate** — click the blue `译` button to translate instantly
- **3-engine fallback** — Baidu API → Google Translate → MyMemory, zero-config fallback
- **LRU cache** — repeated selections return instantly without API calls
- **System tray** — runs quietly in the background, right-click to access **Settings** or **Exit**
- **DPI-aware** — correct positioning on high-DPI / scaled displays
- **Screen-edge clamping** — button and popup never go off-screen
- **Configurable** — API keys, source/target language, display timeout all settable via GUI

### Screenshots

```
 1. Select text anywhere          2. Click the floating button      3. Read translation
 ┌────────────────────┐           ┌────────────────────┐           ┌────────────────────┐
 │ Hello world, this  │           │ Hello world, this  │           │ Hello world, this  │
 │ is a test ████████ │           │ is a test.     [译] │           │ is a test.         │
 │                    │           │                    │           │                    │
 └────────────────────┘           └────────────────────┘           ┌────────────────────┐
                                                                    │ Hello world, this  │
                                                                    │ is a test.         │
                                                                    │────────────────────│
                                                                    │ 你好世界，这是一个  │
                                                                    │ 测试。         [关闭]│
                                                                    └────────────────────┘
```

### Requirements

- Windows 10 / 11
- Python 3.10+

### Quick Start

```bash
pip install -r requirements.txt
python main.py
```

### Build Standalone EXE

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "TranslatorApp" --hidden-import pystray._win32 --hidden-import PIL._tkinter_finder main.py
```

Output: `dist/TranslatorApp.exe` (~16 MB). Double-click to run, no console window.

### Architecture

```
main.py          Entry point — tkinter mainloop + system tray + module orchestration
monitor.py       pynput mouse/keyboard hooks — detects text selection via drag/double-click/Ctrl+C
ui.py            FloatingButton + TranslationPopup — borderless topmost tkinter windows
translator.py    Baidu → Google → MyMemory + 128-entry LRU cache
settings_ui.py   4-tab settings window (API / Language / Display / About)
config.py        JSON config persistence (config.json next to EXE)
```

### Settings

Right-click tray icon → **Settings**:

| Tab | Options |
|-----|---------|
| API | Baidu APP ID & Secret Key |
| Language | Source language (auto-detect by default), Target language |
| Display | Button auto-hide timeout (1–10s), Popup timeout (5–60s) |
| About | Version, developer info, tech stack |

Settings take effect immediately — no restart needed.

### Translation Engines

| Priority | Engine | Requires |
|----------|--------|----------|
| 1 | Baidu Translate | Free APP ID from [fanyi-api.baidu.com](https://fanyi-api.baidu.com) |
| 2 | Google Translate | None (via `deep-translator`) |
| 3 | MyMemory | None (free public API) |

### License

MIT

---

<a name="chinese"></a>
## 中文

一个轻量级 Windows 小工具：鼠标在任意窗口选中文字后，光标附近会出现一个浮动的「译」按钮，点一下即可翻译，无需复制粘贴、切换窗口。

### 功能

- **自动检测选中** — 鼠标拖拽、双击、手动 `Ctrl+C` 均会触发浮动按钮
- **一键翻译** — 点击蓝色「译」按钮即时翻译
- **三级翻译引擎** — 百度 API → Google 翻译 → MyMemory，无感自动降级
- **LRU 缓存** — 选中相同文本时无需重复请求 API，即时返回
- **系统托盘** — 后台静默运行，右键可进入设置或退出
- **DPI 适配** — 高 DPI / 缩放显示屏下定位精准
- **屏幕边界适配** — 按钮和翻译弹窗永不出屏
- **可视化设置** — API 密钥、源语言/目标语言、显示时长均可通过 GUI 修改

### 运行环境

- Windows 10 / 11
- Python 3.10+

### 快速开始

```bash
pip install -r requirements.txt
python main.py
```

### 打包为独立 EXE

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "TranslatorApp" --hidden-import pystray._win32 --hidden-import PIL._tkinter_finder main.py
```

输出文件：`dist/TranslatorApp.exe`（约 16 MB），双击运行，无控制台窗口。

### 项目结构

```
main.py          入口 — tkinter 主循环 + 系统托盘 + 模块调度
monitor.py       pynput 鼠标/键盘钩子 — 拖拽/双击/Ctrl+C 检测文本选中
ui.py            浮动按钮 + 翻译弹窗 — 无边框置顶 tkinter 窗口
translator.py    百度 → Google → MyMemory + 128 条 LRU 缓存
settings_ui.py   四页设置窗口（API / 语言 / 显示 / 关于）
config.py        JSON 配置持久化（config.json 与 EXE 同目录）
```

### 设置

右键托盘图标 → **设置**：

| 标签页 | 可配置项 |
|--------|----------|
| API 设置 | 百度翻译 APP ID 和密钥 |
| 翻译语言 | 源语言（默认自动检测）、目标语言 |
| 通用 | 按钮显示时长（1–10 秒）、弹窗显示时长（5–60 秒） |
| 关于 | 开发者、版本号、技术栈信息 |

修改后点保存即刻生效，无需重启。

### 翻译引擎

| 优先级 | 引擎 | 要求 |
|--------|------|------|
| 1 | 百度翻译 | 在 [fanyi-api.baidu.com](https://fanyi-api.baidu.com) 免费注册获取 APP ID |
| 2 | Google 翻译 | 无需（通过 deep-translator） |
| 3 | MyMemory | 无需（免费公开 API） |

### 许可证

MIT
