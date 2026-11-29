import pytest
from core import database


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    db_file = tmp_path / "test_portfolio.db"
    monkeypatch.setattr(database, "DB_PATH", str(db_file))
    database.init_db()
    return db_file


def test_add_and_get_portfolio(temp_db):
    database.add_or_update_asset(101, "THYAO.IS", 10, 250.0)
    rows = database.get_portfolio(101)
    assert rows == [("THYAO.IS", 10.0, 250.0)]


def test_weighted_average_cost(temp_db):
    database.add_or_update_asset(101, "THYAO.IS", 10, 250.0)
    database.add_or_update_asset(101, "THYAO.IS", 10, 350.0)
    rows = database.get_portfolio(101)
    assert len(rows) == 1
    ticker, amount, avg_price = rows[0]
    assert ticker == "THYAO.IS"
    assert amount == pytest.approx(20.0)
    assert avg_price == pytest.approx(300.0)


def test_remove_asset(temp_db):
    database.add_or_update_asset(101, "MAC", 5000, 0.12)
    assert database.remove_asset(101, "MAC") is True
    assert database.remove_asset(101, "MAC") is False
    assert database.get_portfolio(101) == []


def test_get_all_users(temp_db):
    database.add_or_update_asset(1, "AAPL", 2, 180.0)
    database.add_or_update_asset(1, "MSFT", 1, 400.0)
    database.add_or_update_asset(2, "YAY", 100, 1.5)
    users = sorted(database.get_all_users())
    assert users == [1, 2]


def test_user_schedule_defaults_and_custom(temp_db):
    database.add_or_update_asset(1, "AAPL", 1, 180.0)
    database.add_or_update_asset(2, "MSFT", 1, 400.0)
    database.set_user_schedule(2, "09:30", "18:00")

    assert database.get_users_by_time("10:15") == [1]
    assert database.get_users_by_time("17:45") == [1]
    assert database.get_users_by_time("09:30") == [2]
    assert database.get_users_by_time("18:00") == [2]
    assert database.get_users_by_time("12:00") == []
