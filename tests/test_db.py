from timetrack import db


def test_add_and_totals(conn):
    db.add_span(conn, 100, 160, "Terminal", "", "终端")
    db.add_span(conn, 160, 220, "Terminal", "", "终端")
    db.add_span(conn, 220, 280, "Safari", "文档", "浏览")
    assert db.add_span(conn, 300, 300, "X", "", "x") == 0
    rows = db.totals(conn, 0, 1000, by="project")
    assert rows[0][0] == "终端" and rows[0][1] == 120
    assert sum(row[1] for row in rows) == 180


def test_day_bounds_and_days(conn):
    start, end = db.day_bounds("2026-11-29")
    assert end - start == 86400
    db.add_span(conn, start + 10, start + 70, "Code", "", "写代码")
    assert "2026-11-29" in db.last_days(conn)
