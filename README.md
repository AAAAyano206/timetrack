# timetrack

本机时间追踪：只记前台应用，按项目归类，出日报周报。

[![test](https://github.com/AAAAyano206/timetrack/actions/workflows/test.yml/badge.svg)](https://github.com/AAAAyano206/timetrack/actions/workflows/test.yml)
[![release](https://github.com/AAAAyano206/timetrack/actions/workflows/release.yml/badge.svg)](https://github.com/AAAAyano206/timetrack/actions/workflows/release.yml)

## 安装

```bash
pipx install git+https://github.com/AAAAyano206/timetrack
```

## 快速开始

```bash
timetrack track            # 开始记录，Ctrl-C 结束（每 15 秒采一次）
timetrack report           # 今天的日报
timetrack report --by app  # 按 App 而不是项目
timetrack week             # 最近七天
timetrack rules add "github" 开源    # 自定义归类：匹配 App 名或窗口标题
```

日报长这样：

```
📅 2026-11-29
  写代码     ██████████████████   3h12m  58%  42 段
  终端       ██████░░░░░░░░░░░░     58m  18%  11 段
  沟通       ███░░░░░░░░░░░░░░░     32m  10%   6 段
  合计 5h30m
```

## 归类

默认规则覆盖终端、写代码、浏览、沟通、写作、设计、文件、娱乐。自定义规则写在 `~/.timetrack/rules.json`，优先于默认规则；`pattern` 是正则，会同时匹配 App 名和窗口标题。

空闲超过 `--idle` 秒（默认 300）的样本记成「空闲」，不计入具体项目。

## 数据与隐私

全部本地：`~/.timetrack/events.db`（SQLite）+ `rules.json`。不联网、不截图、不读窗口内容，只通过 AppleScript 取前台 App 名。

## 命令

| 命令 | 作用 |
| --- | --- |
| `track [--interval 15] [--idle 300] [--once]` | 采样并合并成片段 |
| `report [--day today\|YYYY-MM-DD] [--by project\|app] [--json]` | 日报 |
| `week [--json]` | 最近七天 |
| `rules [list\|add PATTERN PROJECT]` | 查看/添加归类规则 |
| `days [--limit 14]` | 有记录的日期 |

## 开发

```bash
uv venv .venv && uv pip install -e ".[dev]"
.venv/bin/python -m pytest
```

## 发版

```bash
git tag -a v0.2.0 -m "v0.2.0" && git push origin main v0.2.0
```

## License

MIT © 2026 ayano
