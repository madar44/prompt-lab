"""Terminal colors. Falls back to plain text when unsupported (pipe, NO_COLOR)."""
import os
import sys

_ENABLED = sys.stdout.isatty() and "NO_COLOR" not in os.environ


def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _ENABLED else text


def red(t): return _c("31", t)
def green(t): return _c("32", t)
def yellow(t): return _c("33", t)
def cyan(t): return _c("36", t)
def bold(t): return _c("1", t)
def dim(t): return _c("2", t)


BANNER = r"""
 ___                     _     _          _
| _ \_ _ ___ _ __  _ __ | |_  | |   __ _ | |__
|  _/ '_/ _ \ '  \| '_ \|  _| | |__/ _` || '_ \
|_| |_| \___/_|_|_| .__/ \__| |____\__,_||_.__/
                  |_|   prompt injection lab
"""
