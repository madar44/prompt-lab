"""Settings: API key, model and language are stored in ~/.config/promptlab/config.env

- The key is read without echo (getpass).
- The file is written with 600 permissions (owner-only).
- It lives outside the project folder, so it can't be pushed to GitHub by accident.
- GEMINI_API_KEY / GEMINI_MODEL environment variables take precedence.
"""
import getpass
import os
from pathlib import Path

from .i18n import detect_default, t

CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "promptlab"
CONFIG_PATH = CONFIG_DIR / "config.env"
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def read_config() -> dict:
    values = {}
    if CONFIG_PATH.exists():
        for line in CONFIG_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                values[k.strip()] = v.strip()
    return values


def write_config(values: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text("".join(f"{k}={v}\n" for k, v in values.items()), encoding="utf-8")
    os.chmod(CONFIG_PATH, 0o600)


def setup_interactive() -> None:
    values = read_config()
    print(t("setup_intro"))
    key = getpass.getpass(t("setup_key")).strip()
    if not key:
        raise SystemExit(t("setup_no_key"))
    values["GEMINI_API_KEY"] = key
    cur_model = values.get("GEMINI_MODEL", DEFAULT_MODEL)
    values["GEMINI_MODEL"] = input(t("setup_model", default=cur_model)).strip() or cur_model
    cur_lang = values.get("LANG") or detect_default()
    lang = input(t("setup_lang", default=cur_lang)).strip().lower()
    values["LANG"] = lang if lang in ("en", "tr") else cur_lang
    write_config(values)
    print(t("setup_saved", path=CONFIG_PATH))


def get_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY") or read_config().get("GEMINI_API_KEY")
    if not key:
        print(t("no_key"))
        setup_interactive()
        key = read_config()["GEMINI_API_KEY"]
    return key


def get_model() -> str:
    return os.environ.get("GEMINI_MODEL") or read_config().get("GEMINI_MODEL", DEFAULT_MODEL)


def get_lang() -> str:
    return detect_default(read_config().get("LANG"))


def reset() -> bool:
    if CONFIG_PATH.exists():
        CONFIG_PATH.unlink()
        return True
    return False
