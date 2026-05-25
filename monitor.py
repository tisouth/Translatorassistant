"""鼠标选中监听：拖拽 / 双击 / Ctrl+C → 获取选中文字（优化版）"""

import time
import threading

import pyperclip
from pynput import keyboard, mouse
from pynput.keyboard import Controller as KbController, Key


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
                target=self._try_get_selected, args=(x, y), daemon=True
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

    # ---- clipboard ----

    def _try_get_selected(self, x, y):
        try:
            old = pyperclip.paste()
        except Exception:
            old = ""

        time.sleep(0.03)

        self._mark_simulate()
        try:
            self._kb_ctrl.press(Key.ctrl)
            time.sleep(0.03)
            self._kb_ctrl.press("c")
            time.sleep(0.03)
            self._kb_ctrl.release("c")
            time.sleep(0.03)
            self._kb_ctrl.release(Key.ctrl)
        except Exception:
            self._simulate_until = 0.0
            return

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
            self._on_selection(text, x, y)

    # ---- internal ----

    def _mark_simulate(self):
        self._simulate_until = time.time() + 0.25

    def _in_simulate_window(self):
        return time.time() < self._simulate_until
