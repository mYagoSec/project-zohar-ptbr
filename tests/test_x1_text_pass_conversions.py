"""Regression tests for Episode I's literal percentages in program text tables."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools", "port"))
import text_pass


CASES = (
    ("x1", b"10% a", ""),
    ("x1", b"10% of", ""),
    ("x1", b"%a", "a"),
    ("x1", b"%d %s", "ds"),
    ("x1", b"%%", ""),
    ("x1", b"% d", ""),
    ("x2", b"% d", "d"),
    ("x3", b"% d", "d"),
)

for game, data, expected in CASES:
    text_pass.configure(game)
    actual = text_pass.conversions(data)
    if actual != expected:
        raise AssertionError(
            f"{game}: conversions({data!r}) = {actual!r}, expected {expected!r}"
        )
