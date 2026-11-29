import pytest

from timetrack import db


@pytest.fixture
def conn(tmp_path):
    connection = db.connect(tmp_path / "events.db")
    yield connection
    connection.close()
