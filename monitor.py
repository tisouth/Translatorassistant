"""鼠标选中监听：拖拽 / 双击 / Ctrl+C → 获取选中文字（优化版）"""

import ctypes
import time
import threading

import pyperclip
from pynput import keyboard, mouse
from pynput.keyboard import Controller as KbController, Key


def _modifier_held():
    """检测 Ctrl / Alt / Shift / Win 是否被按住（截屏工具等场景跳过）"""
    try:
        for vk in (0x10, 0x11, 0x12, 0x5B, 0x5C):
            if ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000:
                return True
    except Exception:
        pass
    return False


def fetch_selected_text():
    """模拟 Ctrl+C 获取当前选中文字，保留原剪贴板。返回文字或 None"""
    try:
        old = pyperclip.paste()
    except Exception:
        old = ""

    time.sleep(0.03)

    kb = KbController()
    kb.press(Key.ctrl)
    time.sleep(0.03)
    kb.press("c")
    time.sleep(0.03)
    kb.release("c")
    time.sleep(0.03)
    kb.release(Key.ctrl)

    time.sleep(0.06)

    try:
        text = pyperclip.paste()
    except Exception:
        text = ""

    try:
        if text != old:
            pyperclip.copy(old)
    except Exception:
        pass

    if text and text.strip() and text != old:
        return text.strip()
    return None


class SelectionMonitor:
    def __init__(self, on_selection):
        self._on_selection = on_selection

        self._mouse_listener = None
        self._kb_listener = None
        self._kb_ctrl = KbController()
        self._mouse_ctrl = mouse.Controller()

        self._drag_start = None
        self._last_release_time = 0.0
        self._last_release_pos = None

        self._ctrl_held = False
        self._simulate_until = 0.0
        self._running = False

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._mouse_listener = mouse.Listener(on_click=self._on_click)
        self._kb_listener = keyboard.Listener(
            on_press=self._on_press, on_release=self._on_release
        )
        self._mouse_listener.start()
        self._kb_listener.start()

    def stop(self) -> None:
        self._running = False
        for lst in (self._mouse_listener, self._kb_listener):
            if lst is not None:
                try:
                    lst.stop()
                except Exception:
                    pass

    # ---- mouse ----

    def _on_click(self, x, y, button, pressed):
        if button != mouse.Button.left:
            return

        if pressed:
            self._drag_start = (x, y)
            return

        if self._drag_start is None:
            return

        sx, sy = self._drag_start
        dist = ((x - sx) ** 2 + (y - sy) ** 2) ** 0.5

        now = time.time()
        is_double = (
            self._last_release_pos is not None
            and (now - self._last_release_time) < 0.5
            and abs(x - self._last_release_pos[0]) < 5
            and abs(y - self._last_release_pos[1]) < 5
        )

        self._last_release_time = now
        self._last_release_pos = (x, y)
        self._drag_start = None

        if dist > 5 or is_double:
            threading.Thread(
                target=self._delayed_capture, args=(x, y), daemon=True
            ).start()

    # ---- keyboard ----

    def _on_press(self, key):
        if self._in_simulate_window():
            return
        try:
            if key in (Key.ctrl_l, Key.ctrl_r):
                self._ctrl_held = True
        except Exception:
            pass
        try:
            if hasattr(key, "char") and key.char == "c" and self._ctrl_held:
                threading.Thread(target=self._on_manual_copy, daemon=True).start()
        except Exception:
            pass

    def _on_release(self, key):
        if self._in_simulate_window():
            return
        try:
            if key in (Key.ctrl_l, Key.ctrl_r):
                self._ctrl_held = False
        except Exception:
            pass

    def _on_manual_copy(self):
        time.sleep(0.08)
        try:
            text = pyperclip.paste()
        except Exception:
            return
        if text and text.strip():
            pos = self._mouse_ctrl.position
            self._on_selection(text, pos[0], pos[1])

    def _delayed_capture(self, x, y):
        """等待选择完成后抓取文字，再通知主程序"""
        if _modifier_held():
            return  # 截屏 / 快捷键操作中，不触发
        time.sleep(0.15)
        if _modifier_held():
            return  # 延迟后仍按住修饰键，跳过
        self._mark_simulate()
        text = fetch_selected_text()
        self._on_selection(text, x, y)

    # ---- internal ----

    def _mark_simulate(self):
        self._simulate_until = time.time() + 0.25

    def _in_simulate_window(self):
        return time.time() < self._simulate_until
