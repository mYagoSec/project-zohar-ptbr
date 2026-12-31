#!/usr/bin/env python3
"""Tests for low-I/O options of the X1 battle sweep."""

import os
from types import SimpleNamespace

from x1_battle_sweep import (battle_capture_arguments, battle_process_launch, battle_process_stop,
                             battle_zscript_path)


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    work = os.path.join("runs", "1.2")
    disabled = SimpleNamespace(no_captures=True, capture_every=50)
    check(battle_capture_arguments(disabled, work) == [],
          "--no-captures must omit screenshot arguments without changing the game arguments")

    enabled = SimpleNamespace(no_captures=False, capture_every=75)
    expected = [
        "--capture", os.path.join(work, "f%05d.png"),
        "--capture-every", "75",
    ]
    check(battle_capture_arguments(enabled, work) == expected,
          "the normal sweep keeps its configured screenshots and interval")

    explicit = SimpleNamespace(zscript=os.path.join("tools", "zscript.exe"), zohar=os.path.join("app", "zohar.exe"))
    check(battle_zscript_path(explicit) == os.path.abspath(explicit.zscript),
          "--zscript must honour the explicit executable path used by the sweep kit")

    windows_command, windows_options = battle_process_launch(["zohar.exe", "--game", "x1"], windows=True)
    check(windows_command == ["zohar.exe", "--game", "x1"],
          "Windows must launch the executable directly without the POSIX stdbuf wrapper")
    check(windows_options == {"creationflags": 0x00000200},
          "Windows must request a separate process group without start_new_session")

    class ProcessStub:
        def __init__(self):
            self.killed = False

        def kill(self):
            self.killed = True

    process = ProcessStub()
    battle_process_stop(process, windows=True)
    check(process.killed, "Windows timeout handling must use Popen.kill")

    posix_command, posix_options = battle_process_launch(["./zohar", "--game", "x1"], windows=False)
    check(posix_command == ["stdbuf", "-oL", "./zohar", "--game", "x1"],
          "POSIX must keep stdbuf line-buffered logs")
    check(posix_options == {"start_new_session": True},
          "POSIX must keep process-group isolation")

    print("X1 battle sweep option and process tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
