"""鼠标选中翻译助手 — 主入口（百度翻译 API + LRU 缓存加速）

后台运行，选中文字后在光标旁出现"译"按钮，点击翻译。
系统托盘右键可退出。
"""

import ctypes
import os
import sys
import threading
import tkinter as tk

# 声明 DPI 感知，避免高缩放率下 tkinter 与 pynput 坐标系不一致
if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PerMonitor
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

import pyperclip
import pystray
from PIL import Image, ImageDraw

import config
from monitor import SelectionMonitor, fetch_selected_text
from settings_ui import SettingsWindow
from translator import TranslationService
from ui import FloatingButton, TranslationPopup


def _build_tray_icon():
    """用 Pillow 绘制 64×64 托盘图标"""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((6, 6, 58, 58), fill="#2196F3")
    draw.ellipse((24, 24, 40, 40), fill="white")
    return img


class TranslateApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title("翻译助手")

        self.translator = TranslationService()
        self.floating_btn = FloatingButton(self.root)
        self.popup = TranslationPopup(self.root)
        self.settings_win = SettingsWindow(self.root)
        self.monitor = SelectionMonitor(self._on_text_selected)

        self._tray_icon: pystray.Icon | None = None
        self._translating = False

    # ---- callbacks ----

    def _on_text_selected(self, text: str | None, x: int, y: int) -> None:
        if self._translating:
            return
        # text=None 表示拖拽选中（等点按钮再取文字）
        # text 有值表示用户手动 Ctrl+C
        self.root.after(0, self._show_button, text, x, y)

    def _show_button(self, text: str | None, x: int, y: int) -> None:
        self.floating_btn.show(text, x, y, on_translate=lambda: self._on_translate_click(text))

    def _on_translate_click(self, text: str | None) -> None:
        # text 有值 = 选中时已成功抓取，直接用
        # text 为 None = 抓取失败（如选中了不可复制的元素），点按钮时再试一次
        if text is None:
            text = fetch_selected_text()
        if text:
            self._start_translate(text)

    def _start_translate(self, text: str) -> None:
        if self._translating:
            return
        self._translating = True
        self.floating_btn.set_loading()
        # 翻译在后台线程执行，命中缓存时几乎瞬间返回
        threading.Thread(target=self._do_translate, args=(text,), daemon=True).start()

    def _do_translate(self, text: str) -> None:
        try:
            result = self.translator.translate(text)
            self.root.after(0, self._show_result, text, result)
        except Exception as exc:
            self.root.after(0, self._show_error, str(exc))
        finally:
            self._translating = False

    def _show_result(self, original: str, translated: str) -> None:
        pos = self.floating_btn.get_position()
        self.floating_btn.hide()
        self.popup.show(original, translated, pos[0], pos[1])
        if config.load().get("auto_copy_result", False):
            try:
                pyperclip.copy(translated)
            except Exception:
                pass

    def _show_error(self, msg: str) -> None:
        pos = self.floating_btn.get_position()
        self.floating_btn.hide()
        self.popup.show_error(msg, pos[0], pos[1])

    def _open_settings(self) -> None:
        self.root.after(0, self.settings_win.open)

    # ---- lifecycle ----

    def run(self) -> None:
        threading.Thread(target=self._run_tray, daemon=True).start()
        self.monitor.start()
        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.root.mainloop()

    def _run_tray(self) -> None:
        try:
            menu = pystray.Menu(
                pystray.MenuItem("设置", self._open_settings),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("退出翻译助手", self.quit),
            )
            self._tray_icon = pystray.Icon(
                "translator", _build_tray_icon(), "鼠标选中翻译助手", menu
            )
            self._tray_icon.run()
        except Exception:
            pass

    def quit(self, *_args) -> None:
        self.monitor.stop()
        self.floating_btn.hide()
        self.popup.hide()
        if self._tray_icon is not None:
            try:
                self._tray_icon.stop()
            except Exception:
                pass
        try:
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)


if __name__ == "__main__":
    TranslateApp().run()
