from types import SimpleNamespace
from unittest.mock import MagicMock
import pandas as pd
import pytest

from core import finance


def test_is_fund_code():
    assert finance.is_fund_code("YAY") is True
    assert finance.is_fund_code("MAC") is True
    assert finance.is_fund_code("TI3") is True
    assert finance.is_fund_code("AAPL") is False
    assert finance.is_fund_code("THYAO.IS") is False
    assert finance.is_fund_code("123") is False


def test_is_stock_code():
    assert finance.is_stock_code("AAPL") is True
    assert finance.is_stock_code("THYAO.IS") is True
    assert finance.is_stock_code("MSFT") is True
    assert finance.is_stock_code("YAY") is False
    assert finance.is_stock_code("MAC") is False


def test_get_current_price_from_tefas_latest_date():
    df_tefas = pd.DataFrame(
        [
            {"fund_code": "MAC", "date": "2026-11-27", "price": 0.11},
            {"fund_code": "MAC", "date": "2026-11-28", "price": 0.13},
            {"fund_code": "YAY", "date": "2026-11-28", "price": 1.25},
        ]
    )
    assert finance.get_current_price("MAC", df_tefas) == pytest.approx(0.13)


def test_get_current_price_stock_via_yfinance(monkeypatch):
    mock_ticker = MagicMock()
    mock_ticker.fast_info = SimpleNamespace(last_price=275.5)
    monkeypatch.setattr(finance.yf, "Ticker", lambda symbol: mock_ticker)

    assert finance.get_current_price("THYAO.IS", None) == pytest.approx(275.5)


def test_get_current_price_fund_falls_back_to_yfinance_when_missing(monkeypatch):
    df_tefas = pd.DataFrame([{"fund_code": "YAY", "date": "2026-11-28", "price": 1.25}])
    mock_ticker = MagicMock()
    mock_ticker.fast_info = SimpleNamespace(last_price=42.0)
    monkeypatch.setattr(finance.yf, "Ticker", lambda symbol: mock_ticker)

    assert finance.get_current_price("MAC", df_tefas) == pytest.approx(42.0)
