"""按规则把 App / 窗口标题归类到项目。"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

DEFAULT_RULES: List[Tuple[str, str]] = [
    (r"(?i)iterm|terminal|warp|kitty|alacritty", "终端"),
    (r"(?i)code|cursor|xcode|pycharm|idea|sublime|zed|neovim|nvim|emacs", "写代码"),
    (r"(?i)safari|chrome|firefox|arc|edge", "浏览"),
    (r"(?i)slack|wechat|telegram|discord|mail|messages|qq|feishu|lark", "沟通"),
    (r"(?i)notes|obsidian|notion|raft|craft|typora", "写作"),
    (r"(?i)figma|sketch|photoshop|affinity", "设计"),
    (r"(?i)finder|path ?finder|desktop", "文件"),
    (r"(?i)music|spotify|podcasts|vlc|iina|bilibili|youtube", "娱乐"),
]


def rules_path(home: Optional[Path] = None) -> Path:
    return Path(home or (Path.home() / ".timetrack")) / "rules.json"


def load_rules(home: Optional[Path] = None) -> List[Tuple[str, str]]:
    rules = list(DEFAULT_RULES)
    path = rules_path(home)
    if path.exists():
        try:
            custom = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            return rules
        for item in custom.get("rules", []):
            if "pattern" in item and "project" in item:
                rules.insert(0, (item["pattern"], item["project"]))
    return rules


def save_rules(rules: List[Dict[str, str]], home: Optional[Path] = None) -> Path:
    path = rules_path(home)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"rules": rules}, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def classify(app: str, title: str = "", rules: Optional[List[Tuple[str, str]]] = None) -> str:
    rules = rules if rules is not None else DEFAULT_RULES
    haystack = "%s\n%s" % (app, title)
    for pattern, project in rules:
        try:
            if re.search(pattern, haystack):
                return project
        except re.error:
            continue
    return app
