"""配置持久化 — JSON 文件读写"""

import json
import os
import sys


CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(sys.argv[0] if sys.argv[0] else __file__)),
    "config.json",
)

DEFAULTS = {
    "appid": "your_appid",
    "secret": "your_secret",
    "source_lang": "auto",
    "target_lang": "zh",
    "button_timeout": 2,
    "popup_timeout": 15,
    "auto_copy_result": False,
    "popup_selectable": False,
}


def load() -> dict:
    if not os.path.exists(CONFIG_PATH):
        return dict(DEFAULTS)
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 补齐缺失字段
        for k, v in DEFAULTS.items():
            data.setdefault(k, v)
        return data
    except Exception:
        return dict(DEFAULTS)


def save(data: dict) -> None:
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
