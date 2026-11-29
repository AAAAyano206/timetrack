from timetrack.sample import Tracker


def test_tracker_merges_same_app():
    tracker = Tracker(lambda app, title: "p")
    assert tracker.sample("Code", "a.py", 100) is None
    assert tracker.sample("Code", "a.py", 130) is None
    finished = tracker.sample("Safari", "x", 160)
    assert finished == (100, 160, "Code", "a.py")
    assert tracker.finish(200) == (160, 200, "Safari", "x")


def test_tracker_empty_app():
    tracker = Tracker()
    tracker.sample("", "", 1)
    assert tracker.finish(10) is None
