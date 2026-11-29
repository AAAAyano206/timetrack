"""把片段整理成日报 / 周报。"""

from __future__ import annotations

import datetime as dt
from typing import Dict, List


def human_duration(seconds: int) -> str:
    seconds = max(0, int(seconds))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return "%dh%02dm" % (hours, minutes)
    if minutes:
        return "%dm%02ds" % (minutes, secs)
    return "%ds" % secs


def bar(value: int, maximum: int, width: int = 20) -> str:
    if maximum <= 0:
        return ""
    filled = max(1, int(round(value / float(maximum) * width)))
    return "█" * filled + "░" * (width - filled)


def format_totals(rows: List[tuple], total: int, title: str, by_app: bool = False) -> str:
    lines = [title]
    if not rows:
        lines.append("  这个时间段没有记录")
        return "\n".join(lines)
    biggest = rows[0][1] or 1
    for key, seconds, spans in rows:
        label = (key or "（未归类）") if not by_app else (key or "（未知 App）")
        share = (seconds / float(total) * 100) if total else 0
        lines.append(
            "  %-14s %s %8s  %4.0f%%  %d 段" % (label[:14], bar(seconds, biggest), human_duration(seconds), share, spans)
        )
    lines.append("  合计 %s" % human_duration(total))
    return "\n".join(lines)


def day_label(day: str) -> str:
    if day in ("today", ""):
        return dt.date.today().isoformat()
    return day
