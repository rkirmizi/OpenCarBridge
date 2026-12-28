from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, text

from opencarbridge.database import make_engine, transaction


@pytest.fixture
def engine() -> Iterator[Engine]:
    db = make_engine("sqlite://")
    with db.begin() as connection:
        connection.execute(text("CREATE TABLE demo (value INTEGER)"))
    yield db
    db.dispose()


def test_commit(engine: Engine) -> None:
    with transaction(engine) as session:
        session.execute(text("INSERT INTO demo VALUES (1)"))
    with engine.connect() as connection:
        assert connection.execute(text("SELECT COUNT(*) FROM demo")).scalar_one() == 1


def test_rollback(engine: Engine) -> None:
    with pytest.raises(ValueError):
        with transaction(engine) as session:
            session.execute(text("INSERT INTO demo VALUES (1)"))
            raise ValueError("rollback")
    with engine.connect() as connection:
        assert connection.execute(text("SELECT COUNT(*) FROM demo")).scalar_one() == 0
