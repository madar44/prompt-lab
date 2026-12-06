#!/usr/bin/env python3
"""Entry point: python3 promptlab.py <command>"""
import sys

if sys.version_info < (3, 10):
    sys.exit("prompt-lab requires Python 3.10 or newer.")

from promptlab.cli import main

sys.exit(main())
