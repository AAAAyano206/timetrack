"""采样前台应用 / 空闲时间，合并成时间片段。"""

from __future__ import annotations

import os
import subprocess
import time
from typing import Callable, List, Optional, Tuple

FRONTMOST_SCRIPT = 'tell application "System Events" to get name of first process whose frontmost is true'
IDLE_SCRIPT = "ioreg -c IOHIDSystem | awk '/HIDIdleTime/ {print $NF; exit}'"


def frontmost() -> str:
    """当前前台 App 名；拿不到返回空串。"""

    try:
        proc = subprocess.run(
            ["osascript", "-e", FRONTMOST_SCRIPT], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return proc.stdout.strip() if proc.returncode == 0 else ""


def idle_seconds() -> float:
    """HID 空闲秒数；拿不到返回 0。"""

    try:
        proc = subprocess.run(
            ["sh", "-c", IDLE_SCRIPT], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        return 0.0
    try:
        raw = int(proc.stdout.strip())
    except (TypeError, ValueError):
        return 0.0
    return raw / 1_000_000_000.0


Span = Tuple[int, int, str, str]


class Tracker:
    """把连续相同的 (app, title) 样本合并成一个片段。"""

    def __init__(self, classify: Optional[Callable[[str, str], str]] = None):
        self.classify = classify or (lambda app, title: app)
        self.span: Optional[Span] = None

    def sample(self, app: str, title: str, ts: int) -> Optional[Span]:
        key = (app, title)
        if self.span and (self.span[2], self.span[3]) == key:
            self.span = (self.span[0], ts, app, title)
            return None
        finished = (self.span[0], ts, self.span[2], self.span[3]) if self.span else None
        self.span = (ts, ts, app, title) if app else None
        return finished

    def finish(self, ts: int) -> Optional[Span]:
        finished, self.span = self.span, None
        if not finished:
            return None
        start = finished[0]
        end = max(finished[1], ts)
        if end <= start:
            end = start + 1
        return (start, end, finished[2], finished[3])
