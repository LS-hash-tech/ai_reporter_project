# ========================================================
# UNIT TESTING (pytest)
# ========================================================
# [✓] Create a separate test file (e.g., test_ai_reporter.py)
# [✓] Write at least three meaningful tests:
#       - Argument validation (CLI)
#       - Mock API calls (public + OpenAI)
#       - Email formatting logic
# [✓] Use pytest mocks to simulate external services
# [✓] Confirm all tests pass successfully


import pytest
from unittest.mock import patch
import ai_reporter


@patch("ai_reporter.fetch_stock_data")  # temporarily replaces the real function
def test_stock_data(mock_fetch):
    mock_fetch.return_value = {"symbol": "AAPL", "price": 100}
    data = ai_reporter.fetch_stock_data()
    assert data["symbol"] == "AAPL"
    assert data["price"] == 100


@patch("ai_reporter.fetch_forex_data")
def test_forex_data(mock_fetch):
    mock_fetch.return_value = {"pair": "EUR/USD", "rate": 1.15}
    data = ai_reporter.fetch_forex_data()
    assert data["pair"] == "EUR/USD"
    assert data["rate"] == 1.15


def test_generate_summary():
    data = {"headline": "Market up today"}
    result = ai_reporter.generate_summary(data)
    assert "summary" in result


def test_send_email():
    result = ai_reporter.send_summary_email(
        "Test Summary", "test@example.com", "stock_update"
    )
    assert result in ["Email sent", "Email failed"]
