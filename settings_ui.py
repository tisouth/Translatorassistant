"""设置窗口 — API 密钥 / 语言 / 开发者信息"""

import tkinter as tk
from tkinter import ttk, messagebox

import config

LANG_OPTIONS = [
    ("auto", "自动检测"),
    ("zh", "中文"),
    ("en", "英语"),
    ("ja", "日语"),
    ("ko", "韩语"),
    ("fr", "法语"),
    ("de", "德语"),
    ("es", "西班牙语"),
    ("ru", "俄语"),
    ("pt", "葡萄牙语"),
    ("ar", "阿拉伯语"),
]

LANG_MAP = dict(LANG_OPTIONS)
LANG_REVERSE = {v: k for k, v in LANG_OPTIONS}


class SettingsWindow:
    def __init__(self, root: tk.Tk):
        self._root = root
        self._window: tk.Toplevel | None = None
        self._cfg = config.load()

    def open(self) -> None:
        if self._window is not None:
            self._window.lift()
            self._window.focus_force()
            return

        self._cfg = config.load()
        self._window = tk.Toplevel(self._root)
        self._window.title("翻译助手 — 设置")
        self._window.resizable(False, False)
        self._window.protocol("WM_DELETE_WINDOW", self._close)

        notebook = ttk.Notebook(self._window)
        notebook.pack(fill="both", expand=True, padx=8, pady=8)

        # ---- Tab 1: API 设置 ----
        tab_api = ttk.Frame(notebook)
        notebook.add(tab_api, text="API 设置")
        self._build_api_tab(tab_api)

        # ---- Tab 2: 翻译语言 ----
        tab_lang = ttk.Frame(notebook)
        notebook.add(tab_lang, text="翻译语言")
        self._build_lang_tab(tab_lang)

        # ---- Tab 3: 通用 ----
        tab_general = ttk.Frame(notebook)
        notebook.add(tab_general, text="通用")
        self._build_general_tab(tab_general)

        # ---- Tab 4: 帮助 ----
        tab_help = ttk.Frame(notebook)
        notebook.add(tab_help, text="帮助")
        self._build_help_tab(tab_help)

        # ---- Tab 5: 关于 ----
        tab_about = ttk.Frame(notebook)
        notebook.add(tab_about, text="关于")
        self._build_about_tab(tab_about)

        # 居中
        self._window.update_idletasks()
        w = self._window.winfo_width()
        h = self._window.winfo_height()
        sw = self._window.winfo_screenwidth()
        sh = self._window.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self._window.geometry(f"+{x}+{y}")
        self._window.deiconify()

    # ---- API Tab ----

    def _build_api_tab(self, parent: ttk.Frame) -> None:
        frame = ttk.Frame(parent, padding=16)
        frame.pack(fill="x")

        ttk.Label(frame, text="百度翻译 API 密钥", font=("Microsoft YaHei", 10, "bold")).pack(anchor="w", pady=(0, 12))

        # APP ID
        row1 = ttk.Frame(frame)
        row1.pack(fill="x", pady=4)
        ttk.Label(row1, text="APP ID：", width=10).pack(side="left")
        self._var_appid = tk.StringVar(value=self._cfg.get("appid", ""))
        ttk.Entry(row1, textvariable=self._var_appid, width=42).pack(side="left")

        # 密钥
        row2 = ttk.Frame(frame)
        row2.pack(fill="x", pady=4)
        ttk.Label(row2, text="密钥：", width=10).pack(side="left")
        self._var_secret = tk.StringVar(value=self._cfg.get("secret", ""))
        ttk.Entry(row2, textvariable=self._var_secret, width=42, show="*").pack(side="left")

        # 说明
        ttk.Label(
            frame,
            text="在 https://fanyi-api.baidu.com 注册并开通「通用翻译 API」后可获取",
            foreground="#888888",
            font=("Microsoft YaHei", 8),
        ).pack(anchor="w", pady=(8, 12))

        btn_row = ttk.Frame(frame)
        btn_row.pack(fill="x")
        ttk.Button(btn_row, text="保存", command=self._save_api).pack(side="right", padx=4)
        ttk.Button(btn_row, text="取消", command=self._close).pack(side="right")

    def _save_api(self) -> None:
        self._cfg["appid"] = self._var_appid.get().strip()
        self._cfg["secret"] = self._var_secret.get().strip()
        config.save(self._cfg)
        messagebox.showinfo("提示", "API 密钥已保存，即刻生效")

    # ---- Language Tab ----

    def _build_lang_tab(self, parent: ttk.Frame) -> None:
        frame = ttk.Frame(parent, padding=16)
        frame.pack(fill="x")

        ttk.Label(frame, text="翻译语言设置", font=("Microsoft YaHei", 10, "bold")).pack(anchor="w", pady=(0, 12))

        cur_src = LANG_MAP.get(self._cfg.get("source_lang", "auto"), "自动检测")
        cur_dst = LANG_MAP.get(self._cfg.get("target_lang", "zh"), "中文")
        label_names = [v for _, v in LANG_OPTIONS]

        # 源语言
        row1 = ttk.Frame(frame)
        row1.pack(fill="x", pady=4)
        ttk.Label(row1, text="源语言：", width=10).pack(side="left")
        self._var_src = tk.StringVar(value=cur_src)
        cb_src = ttk.Combobox(row1, textvariable=self._var_src, values=label_names, state="readonly", width=18)
        cb_src.pack(side="left")

        # 目标语言
        row2 = ttk.Frame(frame)
        row2.pack(fill="x", pady=4)
        ttk.Label(row2, text="目标语言：", width=10).pack(side="left")
        self._var_dst = tk.StringVar(value=cur_dst)
        cb_dst = ttk.Combobox(row2, textvariable=self._var_dst, values=label_names, state="readonly", width=18)
        cb_dst.pack(side="left")

        ttk.Label(
            frame,
            text="源语言选「自动检测」时，API 会自动识别输入语种",
            foreground="#888888",
            font=("Microsoft YaHei", 8),
        ).pack(anchor="w", pady=(8, 12))

        btn_row = ttk.Frame(frame)
        btn_row.pack(fill="x")
        ttk.Button(btn_row, text="保存", command=self._save_lang).pack(side="right", padx=4)
        ttk.Button(btn_row, text="取消", command=self._close).pack(side="right")

    def _save_lang(self) -> None:
        src_label = self._var_src.get()
        dst_label = self._var_dst.get()
        self._cfg["source_lang"] = LANG_REVERSE.get(src_label, "auto")
        self._cfg["target_lang"] = LANG_REVERSE.get(dst_label, "zh")
        config.save(self._cfg)
        messagebox.showinfo("提示", "语言设置已保存，即刻生效")

    # ---- General Tab ----

    def _build_general_tab(self, parent: ttk.Frame) -> None:
        frame = ttk.Frame(parent, padding=16)
        frame.pack(fill="x")

        ttk.Label(frame, text="显示设置", font=("Microsoft YaHei", 10, "bold")).pack(anchor="w", pady=(0, 12))

        # 按钮显示时长
        row1 = ttk.Frame(frame)
        row1.pack(fill="x", pady=6)
        ttk.Label(row1, text="按钮显示时长：", width=14).pack(side="left")
        self._var_btn_timeout = tk.IntVar(value=self._cfg.get("button_timeout", 2))
        ttk.Spinbox(
            row1, from_=1, to=10, textvariable=self._var_btn_timeout, width=5
        ).pack(side="left")
        ttk.Label(row1, text="秒（选中文字后按钮保留多久自动消失）", foreground="#888888").pack(side="left", padx=4)

        # 弹窗显示时长
        row2 = ttk.Frame(frame)
        row2.pack(fill="x", pady=6)
        ttk.Label(row2, text="翻译弹窗时长：", width=14).pack(side="left")
        self._var_popup_timeout = tk.IntVar(value=self._cfg.get("popup_timeout", 15))
        ttk.Spinbox(
            row2, from_=5, to=60, textvariable=self._var_popup_timeout, width=5
        ).pack(side="left")
        ttk.Label(row2, text="秒（翻译结果弹窗保留多久）", foreground="#888888").pack(side="left", padx=4)

        # 翻译后自动复制
        row3 = ttk.Frame(frame)
        row3.pack(fill="x", pady=6)
        self._var_auto_copy = tk.BooleanVar(value=self._cfg.get("auto_copy_result", False))
        ttk.Checkbutton(
            row3, text="翻译后自动复制结果到剪贴板", variable=self._var_auto_copy
        ).pack(side="left")

        # 弹窗内文字可选
        row4 = ttk.Frame(frame)
        row4.pack(fill="x", pady=6)
        self._var_selectable = tk.BooleanVar(value=self._cfg.get("popup_selectable", False))
        ttk.Checkbutton(
            row4, text="允许在翻译弹窗中选中和复制文字", variable=self._var_selectable
        ).pack(side="left")

        btn_row = ttk.Frame(frame)
        btn_row.pack(fill="x", pady=(12, 0))
        ttk.Button(btn_row, text="保存", command=self._save_general).pack(side="right", padx=4)
        ttk.Button(btn_row, text="取消", command=self._close).pack(side="right")

    def _save_general(self) -> None:
        self._cfg["button_timeout"] = self._var_btn_timeout.get()
        self._cfg["popup_timeout"] = self._var_popup_timeout.get()
        self._cfg["auto_copy_result"] = self._var_auto_copy.get()
        self._cfg["popup_selectable"] = self._var_selectable.get()
        config.save(self._cfg)
        messagebox.showinfo("提示", "设置已保存，即刻生效")

    # ---- Help Tab ----

    def _build_help_tab(self, parent: ttk.Frame) -> None:
        canvas = tk.Canvas(parent, width=460, height=360, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scroll_frame = ttk.Frame(canvas)

        scroll_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _section(title: str):
            lbl = ttk.Label(scroll_frame, text=title, font=("Microsoft YaHei", 10, "bold"))
            lbl.pack(anchor="w", pady=(12, 4))

        def _text(content: str):
            lbl = ttk.Label(scroll_frame, text=content, wraplength=420, justify="left")
            lbl.pack(anchor="w", pady=(0, 2))

        def _link(text: str, url: str):
            lbl = tk.Label(scroll_frame, text=text, fg="#2196F3", cursor="hand2",
                          font=("Microsoft YaHei", 9, "underline"))
            lbl.pack(anchor="w", pady=(0, 2))
            lbl.bind("<Button-1>", lambda e: __import__("webbrowser").open(url))

        _section("使用方式")
        _text("1. 在任意窗口中用鼠标选中文字（拖拽或双击均可）")
        _text("2. 光标旁会出现一个蓝色「译」按钮")
        _text("3. 点击按钮 → 自动复制选中文字 → 翻译 → 显示结果")
        _text("4. 也可以先 Ctrl+C 复制文字，再点按钮翻译")
        _text("5. 按钮超时自动消失，也可在「通用」页调整时长")

        _section("翻译引擎")
        _text("默认使用百度翻译 API，需自行获取免费额度。")
        _text("如百度不可用，会自动降级到 Google 翻译和 MyMemory。")

        _section("获取百度翻译 API 密钥")
        _text("1. 打开百度翻译开放平台官网")
        _link("https://fanyi-api.baidu.com", "https://fanyi-api.baidu.com")
        _text("2. 注册 / 登录百度账号")
        _text("3. 点击「产品服务」→「通用翻译 API」→「立即使用」")
        _text("4. 填写个人信息完成实名认证（免费）")
        _text("5. 开通后进入「管理控制台」→「总览」")
        _text("6. 在页面下方可以看到 APP ID 和密钥")
        _text("7. 将 APP ID 和密钥填入本软件的「API 设置」页并保存")
        _text("免费版每月 100 万字符额度，个人使用完全够用。")

        _section("快捷键")
        _text("Ctrl+C 复制文字后，按钮会自动出现，点击即可翻译。")

    # ---- About Tab ----

    def _build_about_tab(self, parent: ttk.Frame) -> None:
        frame = ttk.Frame(parent, padding=24)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="鼠标选中翻译助手", font=("Microsoft YaHei", 14, "bold")).pack(pady=(0, 4))
        ttk.Label(frame, text="v1.0.0", foreground="#888888").pack(pady=(0, 16))

        info = [
            ("开发者", "Code Assistant"),
            ("运行环境", "Windows 10 / 11"),
            ("技术栈", "Python 3 + tkinter + pynput"),
            ("翻译引擎", "百度翻译 API / Google / MyMemory"),
            ("功能", "鼠标选中文字 → 浮动按钮 → 一键翻译"),
        ]
        for label, value in info:
            row = ttk.Frame(frame)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=f"{label}：", width=10, foreground="#555555").pack(side="left")
            ttk.Label(row, text=value).pack(side="left")

    # ----

    def _close(self) -> None:
        if self._window is not None:
            self._window.destroy()
        self._window = None
