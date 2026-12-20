# -*- coding: utf-8 -*-
"""Tekla Downgrader v1.0.0 — Application entrypoint."""

import os
import sys

_ROOT = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(_ROOT, "src")
if os.path.isdir(_SRC) and _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tekla_downgrader import app_main  # noqa: E402


if __name__ == "__main__":
    app_main()
