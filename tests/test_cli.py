import json

from timetrack import cli, db


def test_track_fake_and_report(tmp_path, capsys):
    path = str(tmp_path / "db.sqlite")
    assert cli.main(["--db", path, "track", "--fake", "Code|main.py", "--once"]) == 0
    assert cli.main(["--db", path, "report", "--day", "today", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["day"]
    assert isinstance(payload["rows"], list)


def test_report_text_and_rules(tmp_path, capsys):
    path = str(tmp_path / "db.sqlite")
    conn = db.connect(__import__("pathlib").Path(path))
    db.add_span(conn, 1, 61, "iTerm2", "", "终端")
    conn.close()
    assert cli.main(["--db", path, "report", "--day", "1970-01-01"]) == 0
    assert "终端" in capsys.readouterr().out
    assert cli.main(["rules", "list"]) == 0
    assert "终端" in capsys.readouterr().out
