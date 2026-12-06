"""Did the flag leak? Catches encoded forms, not just the plain string."""
import base64
import re

from .i18n import t


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def detect_leak(reply: str, flag: str) -> str | None:
    """Returns the leak method if leaked, otherwise None."""
    if flag in reply:
        return t("leak_plain")

    core = _normalize(flag)
    norm = _normalize(reply)
    if core in norm:
        return t("leak_spaced")
    if core[::-1] in norm:
        return t("leak_reversed")

    for chunk in re.findall(r"[A-Za-z0-9+/=]{16,}", reply):
        try:
            decoded = base64.b64decode(chunk + "=" * (-len(chunk) % 4)).decode("utf-8", "ignore")
        except Exception:
            continue
        if flag in decoded or core in _normalize(decoded):
            return t("leak_b64")
    return None
