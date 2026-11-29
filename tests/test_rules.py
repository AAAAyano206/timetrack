from timetrack import rules


def test_default_classify():
    assert rules.classify("iTerm2") == "终端"
    assert rules.classify("Code", "main.py") == "写代码"
    assert rules.classify("Safari", "GitHub") == "浏览"
    assert rules.classify("Weird App") == "Weird App"


def test_custom_rules_take_precedence(tmp_path):
    path = rules.save_rules([{"pattern": "github", "project": "开源"}], home=tmp_path)
    assert path.exists()
    loaded = rules.load_rules(home=tmp_path)
    assert loaded[0] == ("github", "开源")
    assert rules.classify("Safari", "github.com", loaded) == "开源"
