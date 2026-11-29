"""命令行入口。"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from . import __version__, db, report, rules, sample


def _conn(args):
    return db.connect(Path(args.db) if args.db else None)


def cmd_track(args) -> int:
    conn = _conn(args)
    rules_list = rules.load_rules()
    tracker = sample.Tracker(lambda app, title: rules.classify(app, title, rules_list))
    interval = max(1, args.interval)
    print("开始记录（每 %d 秒采样，Ctrl-C 结束）" % interval, file=sys.stderr)
    saved = 0
    try:
        while True:
            app = sample.frontmost() if not args.fake else args.fake.split("|")[0]
            title = "" if not args.fake else (args.fake.split("|")[1] if "|" in args.fake else "")
            idle = sample.idle_seconds()
            now = int(time.time())
            if idle > args.idle:
                app, title = "（空闲）", ""
            finished = tracker.sample(app, title, now)
            if finished:
                project = tracker.classify(finished[2], finished[3])
                saved += db.add_span(conn, finished[0], finished[1], finished[2], finished[3], project)
            if args.once:
                break
            time.sleep(interval)
    except KeyboardInterrupt:
        pass
    finished = tracker.finish(int(time.time()))
    if finished:
        project = tracker.classify(finished[2], finished[3])
        saved += db.add_span(conn, finished[0], finished[1], finished[2], finished[3], project)
    print("记录结束，写入 %d 段" % saved, file=sys.stderr)
    return 0


def cmd_report(args) -> int:
    conn = _conn(args)
    start, end = db.day_bounds(args.day)
    rows = db.totals(conn, start, end, by=args.by)
    total = sum(row[1] for row in rows)
    if args.json:
        print(json.dumps({"day": report.day_label(args.day), "total": total, "rows": rows}, ensure_ascii=False, indent=2))
        return 0
    print(report.format_totals(rows, total, "📅 %s" % report.day_label(args.day), by_app=args.by == "app"))
    return 0


def cmd_week(args) -> int:
    conn = _conn(args)
    today = __import__("datetime").date.today()
    start_day = today - __import__("datetime").timedelta(days=6)
    start = int(__import__("datetime").datetime.combine(start_day, __import__("datetime").time.min).timestamp())
    end = int(__import__("datetime").datetime.combine(today + __import__("datetime").timedelta(days=1), __import__("datetime").time.min).timestamp())
    rows = db.totals(conn, start, end, by="project")
    total = sum(row[1] for row in rows)
    if args.json:
        print(json.dumps({"start": start_day.isoformat(), "end": today.isoformat(), "total": total, "rows": rows}, ensure_ascii=False, indent=2))
        return 0
    print(report.format_totals(rows, total, "🗓 最近 7 天（%s → %s）" % (start_day, today)))
    return 0


def cmd_rules(args) -> int:
    if args.action == "add":
        existing = []
        path = rules.rules_path()
        if path.exists():
            try:
                existing = json.loads(path.read_text(encoding="utf-8")).get("rules", [])
            except ValueError:
                existing = []
        existing.append({"pattern": args.pattern, "project": args.project})
        print("写到 %s" % rules.save_rules(existing))
        return 0
    for pattern, project in rules.load_rules():
        print("%-40s → %s" % (pattern, project))
    return 0


def cmd_days(args) -> int:
    conn = _conn(args)
    for day in db.last_days(conn, args.limit):
        print(day)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="timetrack", description="本机时间追踪")
    parser.add_argument("--version", action="version", version="timetrack %s" % __version__)
    parser.add_argument("--db", default="", help="数据库路径（默认 ~/.timetrack/events.db）")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("track", help="开始记录")
    p.add_argument("--interval", type=int, default=15)
    p.add_argument("--idle", type=int, default=300, help="空闲超过多少秒记成空闲（默认 300）")
    p.add_argument("--once", action="store_true", help="只采样一次（调试用）")
    p.add_argument("--fake", default="", help="用固定 'App|标题' 代替真实前台（测试用）")
    p.set_defaults(func=cmd_track)

    p = sub.add_parser("report", help="日报")
    p.add_argument("--day", default="today")
    p.add_argument("--by", choices=("project", "app"), default="project")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("week", help="最近七天")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_week)

    p = sub.add_parser("rules", help="查看/添加归类规则")
    p.add_argument("action", nargs="?", choices=("list", "add"), default="list")
    p.add_argument("pattern", nargs="?", default="")
    p.add_argument("project", nargs="?", default="")
    p.set_defaults(func=cmd_rules)

    p = sub.add_parser("days", help="有记录的日期")
    p.add_argument("--limit", type=int, default=14)
    p.set_defaults(func=cmd_days)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError) as exc:
        print("timetrack: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
