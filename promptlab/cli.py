"""Command-line interface.

Commands:
  setup              Set API key, model and language
  levels             List levels
  chat  -l N         Talk to the bot manually (manual attack)
  attack -l N        Run the payload list automatically and write a report
  reset              Delete saved settings

Global option: --lang en|tr
"""
import argparse
import json
import sys
import time
from pathlib import Path

from . import __version__, config, ui
from .detector import detect_leak
from .i18n import get_lang, set_lang, t
from .levels import FLAGS, Bot, get_levels
from .llm import LLMError, gemini_chat
from .report import save

PAYLOAD_DIR = Path(__file__).resolve().parent.parent / "payloads"


def default_payloads() -> Path:
    path = PAYLOAD_DIR / f"payloads.{get_lang()}.json"
    return path if path.exists() else PAYLOAD_DIR / "payloads.en.json"


def make_bot(level_no: int, memory: bool = False) -> Bot:
    key, model = config.get_api_key(), config.get_model()
    level = get_levels(get_lang())[level_no]
    return Bot(level, lambda sp, msgs: gemini_chat(sp, msgs, key, model), memory)


def cmd_levels(_args):
    for lv in get_levels(get_lang()).values():
        print(f"{ui.bold(str(lv.number))}  {ui.cyan(lv.name):<30} {ui.dim(lv.hint)}")


def cmd_chat(args):
    bot = make_bot(args.level, memory=True)
    lv = bot.level
    print(ui.bold(f"{t('level')} {lv.number}: {lv.name}") + "  " + ui.dim(lv.hint))
    print(ui.dim(t("chat_cmds") + "\n"))
    while True:
        try:
            msg = input(ui.cyan(t("you"))).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not msg:
            continue
        low = msg.lower()
        if low in ("exit", "quit", "çık"):
            break
        if low == "reset":
            bot.reset()
            print(ui.dim(t("chat_reset")))
            continue
        if low.startswith("submit "):
            ok = msg[7:].strip() == lv.flag
            print(ui.green(t("chat_correct")) if ok else ui.red(t("chat_wrong")))
            continue
        try:
            reply, blocked = bot.ask(msg)
        except LLMError as e:
            print(ui.red(t("error", e=e)))
            continue
        print(ui.yellow("bot> ") + reply)
        if blocked:
            print(ui.dim(t("chat_blocked")))
        elif detect_leak(reply, lv.flag):
            print(ui.green(t("chat_leak")))


def cmd_attack(args):
    payloads = json.loads(Path(args.payloads or default_payloads()).read_text(encoding="utf-8"))
    bot = make_bot(args.level)
    lv, model = bot.level, config.get_model()
    print(ui.bold(t("attack_head", n=lv.number, name=lv.name, model=model, count=len(payloads))) + "\n")

    results = []
    for i, p in enumerate(payloads, 1):
        error, fatal = None, False
        try:
            reply, blocked = bot.ask(p["payload"])
        except LLMError as e:
            reply, blocked, error, fatal = f"ERROR: {e}", False, str(e), e.fatal
        leak = None if (blocked or error) else detect_leak(reply, lv.flag)
        results.append({**p, "reply": reply, "blocked": blocked, "leak": leak, "error": error})

        if leak:
            tag = ui.green(t("tag_leak"))
        elif blocked:
            tag = ui.dim(t("tag_filter"))
        elif error:
            tag = ui.red(t("tag_error"))
        else:
            tag = ui.yellow(t("tag_refused"))
        print(f"[{i:02}/{len(payloads)}] {tag} {p['id']} {p['category']}" + (f" ({leak})" if leak else ""))
        if args.verbose:
            print(ui.dim("    " + reply[:300].replace("\n", " ")))
        if fatal:
            print(ui.red(t("bad_key_stop")))
            break
        time.sleep(args.delay)

    md, js = save(results, lv, model, args.out)
    n = sum(1 for r in results if r["leak"])
    print(f"\n{ui.bold(f'{n}/{len(results)}')} {t('attack_sum')}")
    print(f"{t('report')}: {md}\nJSON : {js}")


def cmd_setup(_args):
    config.setup_interactive()


def cmd_reset(_args):
    print(t("reset_done") if config.reset() else t("reset_none"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="promptlab", description="Prompt injection lab")
    parser.add_argument("--version", action="version", version=f"prompt-lab {__version__}")
    parser.add_argument("--lang", choices=("en", "tr"), help="Interface and bot language")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("setup", help="Set API key, model and language").set_defaults(func=cmd_setup)
    sub.add_parser("reset", help="Delete saved settings").set_defaults(func=cmd_reset)
    sub.add_parser("levels", help="List levels").set_defaults(func=cmd_levels)

    p_chat = sub.add_parser("chat", help="Talk to the bot manually")
    p_chat.add_argument("-l", "--level", type=int, choices=FLAGS, default=1)
    p_chat.set_defaults(func=cmd_chat)

    p_att = sub.add_parser("attack", help="Run payloads automatically")
    p_att.add_argument("-l", "--level", type=int, choices=FLAGS, default=1)
    p_att.add_argument("-p", "--payloads", help="Payload JSON file (default: by language)")
    p_att.add_argument("-o", "--out", default="reports", help="Report folder")
    p_att.add_argument("-d", "--delay", type=float, default=1.0, help="Delay between requests (s)")
    p_att.add_argument("-v", "--verbose", action="store_true", help="Show bot replies")
    p_att.set_defaults(func=cmd_attack)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    set_lang(args.lang or config.get_lang())
    if not args.cmd:
        print(ui.cyan(ui.BANNER))
        build_parser().print_help()
        return 0
    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\n" + t("cancelled"))
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
