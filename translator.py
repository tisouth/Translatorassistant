"""多引擎翻译 + LRU 缓存 — 百度优先，Google/MyMemory 降级"""

import hashlib
import random
from collections import OrderedDict

import requests
from deep_translator import GoogleTranslator

import config


class TranslationService:
    """百度 → Google → MyMemory 三级降级，LRU 缓存加速"""

    BAIDU_URL = "https://fanyi-api.baidu.com/api/trans/vip/translate"
    MYMEMORY_URL = "https://api.mymemory.translated.net/get"
    CACHE_SIZE = 128

    def __init__(self):
        cfg = config.load()
        self._appid = cfg.get("appid", "")
        self._secret = cfg.get("secret", "")
        self._source_lang = cfg.get("source_lang", "auto")
        self._target_lang = cfg.get("target_lang", "zh")

        self._cache: OrderedDict[tuple, str] = OrderedDict()

    def translate(self, text: str, target: str | None = None) -> str:
        text = (text or "").strip()
        if not text:
            raise ValueError("没有可翻译的文本")

        # 每次翻译前重载配置，确保设置窗口的修改即刻生效
        cfg = config.load()
        self._appid = cfg.get("appid", "")
        self._secret = cfg.get("secret", "")
        self._source_lang = cfg.get("source_lang", "auto")
        self._target_lang = cfg.get("target_lang", "zh")

        if target is None:
            target = self._target_lang

        cache_key = (text, target)
        if cache_key in self._cache:
            self._cache.move_to_end(cache_key)
            return self._cache[cache_key]

        result = self._translate(text, target)

        if len(self._cache) >= self.CACHE_SIZE:
            self._cache.popitem(last=False)
        self._cache[cache_key] = result
        return result

    def _translate(self, text: str, target: str) -> str:
        errors = []

        # 1) 百度翻译
        try:
            return self._baidu_translate(text, target)
        except Exception as e:
            errors.append(f"百度: {e}")

        # 2) Google Translate
        try:
            return self._google_translate(text, target)
        except Exception as e:
            errors.append(f"Google: {e}")

        # 3) MyMemory
        try:
            return self._mymemory_translate(text, target)
        except Exception as e:
            errors.append(f"MyMemory: {e}")

        raise RuntimeError("; ".join(errors) if errors else "所有翻译服务均不可用，请检查网络后重试")

    # ---- 百度 ----

    def _baidu_translate(self, text: str, target: str) -> str:
        salt = str(random.randint(32768, 65536))
        sign_str = self._appid + text + salt + self._secret
        sign = hashlib.md5(sign_str.encode("utf-8")).hexdigest()

        resp = requests.get(
            self.BAIDU_URL,
            params={
                "q": text,
                "from": self._source_lang,
                "to": target,
                "appid": self._appid,
                "salt": salt,
                "sign": sign,
            },
            timeout=5,
        )
        data = resp.json()

        if "error_code" in data:
            code = data.get("error_code", "")
            msg = data.get("error_msg", "")
            raise RuntimeError(f"百度 [{code}]: {msg}")

        parts = [it.get("dst", "") for it in data.get("trans_result", [])]
        result = "".join(parts)
        if not result:
            raise RuntimeError("百度返回空结果")
        return result

    # ---- Google ----

    def _google_translate(self, text: str, target: str) -> str:
        # Google 用 zh-CN，百度 / MyMemory 用 zh
        t = "zh-CN" if target in ("zh", "zh-CN") else target
        result = GoogleTranslator(source="auto", target=t).translate(text)
        if result and result.strip():
            return result.strip()
        raise RuntimeError("Google 返回空结果")

    # ---- MyMemory ----

    def _mymemory_translate(self, text: str, target: str) -> str:
        resp = requests.get(
            self.MYMEMORY_URL,
            params={"q": text, "langpair": f"auto|{target}"},
            timeout=10,
        )
        data = resp.json()
        result = data.get("responseData", {}).get("translatedText", "")
        if result and result.strip():
            return result.strip()
        raise RuntimeError("MyMemory 返回空结果")
