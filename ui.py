"""浮动按钮 & 翻译结果弹窗（tkinter 实现）"""

import ctypes
import sys
import tkinter as tk

import config


def _screen_clamp(px: int, py: int, w: int, h: int, sw: int, sh: int):
    """返回不超出屏幕边界的坐标 (x, y)"""
    # 右边界：翻到光标左侧
    if px + w > sw - 5:
        px = px - w - 20
    # 下边界：翻到光标上方
    if py + h > sh - 5:
        py = py - h - 20
    # 硬裁剪：无论前面算出来什么，绝不出屏
    px = max(5, min(px, sw - w - 5))
    py = max(5, min(py, sh - h - 5))
    return px, py


class FloatingButton:
    """鼠标旁边的"译"按钮，点击触发翻译"""

    def __init__(self, root: tk.Tk):
        self._root = root
        self._window: tk.Toplevel | None = None
        self._label: tk.Label | None = None
        self._x = 0
        self._y = 0
        self._hide_timer: str | None = None
        self._on_translate = None

    def show(self, _text: str | None, x: int, y: int, on_translate) -> None:
        self.hide()
        self._on_translate = on_translate

        self._window = tk.Toplevel(self._root)
        self._window.overrideredirect(True)
        self._window.attributes("-topmost", True)
        self._window.configure(bg="#4A90D9")

        # 禁止按钮抢焦点，保持原窗口文本选中状态
        if sys.platform == "win32":
            try:
                hwnd = int(self._window.frame(), 16)
                GWL_EXSTYLE = -20
                WS_EX_NOACTIVATE = 0x08000000
                ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                ctypes.windll.user32.SetWindowLongW(
                    hwnd, GWL_EXSTYLE, ex_style | WS_EX_NOACTIVATE
                )
            except Exception:
                pass

        self._label = tk.Label(
            self._window,
            text=" 译 ",
            font=("Microsoft YaHei", 11, "bold"),
            bg="#4A90D9",
            fg="white",
            padx=10,
            pady=4,
            cursor="hand2",
        )
        self._label.pack()
        self._label.bind("<Button-1>", self._on_click)
        self._label.bind("<Enter>", self._on_enter)
        self._label.bind("<Leave>", self._on_leave)

        # 用 req 尺寸（不依赖窗口映射），加硬兜底防止尺寸为 1
        bw = max(self._label.winfo_reqwidth(), 44)
        bh = max(self._label.winfo_reqheight(), 28)

        # 用 tkinter 坐标系拿光标位置，保证与 screenwidth/screenheight 一致
        cx, cy = self._root.winfo_pointerxy()
        sw = self._root.winfo_screenwidth()
        sh = self._root.winfo_screenheight()

        self._x, self._y = _screen_clamp(cx + 10, cy + 10, bw, bh, sw, sh)
        self._window.geometry(f"+{self._x}+{self._y}")
        self._window.deiconify()

        self._reset_timer(config.load().get("button_timeout", 2) * 1000)

    def set_loading(self) -> None:
        if self._label:
            self._label.configure(text=" ... ", cursor="watch")
            self._label.unbind("<Button-1>")

    def hide(self) -> None:
        self._cancel_timer()
        if self._window is not None:
            try:
                self._window.destroy()
            except Exception:
                pass
        self._window = None
        self._label = None
        self._on_translate = None

    def get_position(self):
        return self._x, self._y

    # ---- internal ----

    def _on_click(self, _event=None):
        if self._on_translate:
            self._on_translate()

    def _on_enter(self, _event=None):
        self._cancel_timer()

    def _on_leave(self, _event=None):
        t = max(1, config.load().get("button_timeout", 2) // 2)
        self._reset_timer(t * 1000)

    def _reset_timer(self, ms: int):
        self._cancel_timer()
        self._hide_timer = self._root.after(ms, self.hide)

    def _cancel_timer(self):
        if self._hide_timer is not None:
            self._root.after_cancel(self._hide_timer)
            self._hide_timer = None


class TranslationPopup:
    """翻译结果卡片 + 错误提示"""

    WIDTH = 344

    def __init__(self, root: tk.Tk):
        self._root = root
        self._window: tk.Toplevel | None = None
        self._hide_timer: str | None = None

    def show(self, original: str, translated: str, ref_x: int, ref_y: int) -> None:
        self.hide()
        self._window = self._make_base_window()

        card = tk.Frame(self._window, bg="#FFFFFF", bd=0)
        card.pack(padx=1, pady=1)

        # 原文
        src = tk.Frame(card, bg="#F5F5F5")
        src.pack(fill="x")
        disp = original[:300] + ("..." if len(original) > 300 else "")
        tk.Label(
            src,
            text=disp,
            bg="#F5F5F5",
            fg="#777777",
            font=("Microsoft YaHei", 9),
            wraplength=self.WIDTH - 24,
            justify="left",
            padx=12,
            pady=8,
        ).pack(fill="x")

        tk.Frame(card, height=1, bg="#E0E0E0").pack(fill="x")

        # 译文
        cfg = config.load()
        if cfg.get("popup_selectable", False):
            txt = tk.Text(
                card,
                font=("Microsoft YaHei", 10),
                fg="#1A1A1A",
                bg="#FFFFFF",
                wrap="word",
                relief="flat",
                border=0,
                padx=8,
                pady=6,
                height=min(12, max(2, translated.count("\n") + 1)),
            )
            txt.insert("1.0", translated)
            txt.configure(state="disabled")
            txt.pack(fill="x")
        else:
            tk.Label(
                card,
                text=translated,
                bg="#FFFFFF",
                fg="#1A1A1A",
                font=("Microsoft YaHei", 10),
                wraplength=self.WIDTH - 24,
                justify="left",
                padx=12,
                pady=10,
            ).pack(fill="x")

        self._add_close_button(card)
        self._place(ref_x, ref_y)
        self._bind_hover()
        self._reset_timer(config.load().get("popup_timeout", 15) * 1000)

    def show_error(self, msg: str, ref_x: int, ref_y: int) -> None:
        self.hide()
        self._window = self._make_base_window()

        card = tk.Frame(self._window, bg="#FFFFFF", bd=0)
        card.pack(padx=1, pady=1)

        tk.Label(
            card,
            text=f"翻译失败\n{msg}",
            bg="#FFFFFF",
            fg="#D32F2F",
            font=("Microsoft YaHei", 10),
            wraplength=280,
            justify="left",
            padx=16,
            pady=12,
        ).pack()

        self._add_close_button(card)
        self._place(ref_x, ref_y)
        self._bind_hover()
        self._reset_timer(min(8, config.load().get("popup_timeout", 15)) * 1000)

    def hide(self, _event=None) -> None:
        self._cancel_timer()
        if self._window is not None:
            try:
                self._window.destroy()
            except Exception:
                pass
        self._window = None

    # ---- internal ----

    def _make_base_window(self) -> tk.Toplevel:
        w = tk.Toplevel(self._root)
        w.overrideredirect(True)
        w.attributes("-topmost", True)
        w.configure(bg="#CCCCCC")

        if sys.platform == "win32":
            try:
                hwnd = int(w.frame(), 16)
                GWL_EXSTYLE = -20
                WS_EX_NOACTIVATE = 0x08000000
                ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                ctypes.windll.user32.SetWindowLongW(
                    hwnd, GWL_EXSTYLE, ex_style | WS_EX_NOACTIVATE
                )
            except Exception:
                pass

        return w

    def _add_close_button(self, parent: tk.Frame) -> None:
        bar = tk.Frame(parent, bg="#FFFFFF")
        bar.pack(fill="x", padx=8, pady=(0, 8))
        tk.Button(
            bar,
            text="关闭",
            command=self.hide,
            font=("Microsoft YaHei", 8),
            bg="#EEEEEE",
            fg="#333333",
            bd=0,
            padx=12,
            pady=3,
            cursor="hand2",
        ).pack(side="right")

    def _place(self, ref_x: int, ref_y: int) -> None:
        self._window.update_idletasks()
        w = self._window.winfo_width()
        h = self._window.winfo_height()
        sw = self._root.winfo_screenwidth()
        sh = self._root.winfo_screenheight()

        px, py = _screen_clamp(ref_x, ref_y + 36, w, h, sw, sh)
        self._window.geometry(f"+{px}+{py}")
        self._window.deiconify()

    def _bind_hover(self) -> None:
        self._window.bind("<Enter>", self._on_enter)
        self._window.bind("<Leave>", self._on_leave)

    def _on_enter(self, _event=None):
        self._cancel_timer()

    def _on_leave(self, _event=None):
        t = max(3, config.load().get("popup_timeout", 15) // 3)
        self._reset_timer(t * 1000)

    def _reset_timer(self, ms: int):
        self._cancel_timer()
        self._hide_timer = self._root.after(ms, self.hide)

    def _cancel_timer(self):
        if self._hide_timer is not None:
            self._root.after_cancel(self._hide_timer)
            self._hide_timer = None
