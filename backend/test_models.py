"""
Basic tests for Pydantic models
"""
import pytest
from pydantic import ValidationError
from models.schemas import AnalyzeRequest, IndicatorData, AnalyzeResponse


def test_analyze_request_valid():
    """Test valid AnalyzeRequest creation"""
    request = AnalyzeRequest(symbol="BTC/USDT", interval="1h")
    assert request.symbol == "BTC/USDT"
    assert request.interval == "1h"


def test_analyze_request_invalid_symbol():
    """Test AnalyzeRequest with invalid symbol format"""
    with pytest.raises(ValidationError):
        AnalyzeRequest(symbol="btc-usdt", interval="1h")


def test_analyze_request_invalid_interval():
    """Test AnalyzeRequest with invalid interval"""
    with pytest.raises(ValidationError):
        AnalyzeRequest(symbol="BTC/USDT", interval="5m")


def test_indicator_data_valid():
    """Test valid IndicatorData creation"""
    data = IndicatorData(
        current_price=45000.0,
        rsi=65.4,
        macd={"macd": 120.5, "signal": 110.3, "histogram": 10.2},
        bollinger={"upper": 46000.0, "middle": 45000.0, "lower": 44000.0},
        ma={"ma7": 44800.0, "ma25": 44500.0, "ma99": 43000.0}
    )
    assert data.current_price == 45000.0
    assert data.rsi == 65.4


def test_analyze_response_valid():
    """Test valid AnalyzeResponse creation"""
    indicators = IndicatorData(
        current_price=45000.0,
        rsi=65.4,
        macd={"macd": 120.5, "signal": 110.3, "histogram": 10.2},
        bollinger={"upper": 46000.0, "middle": 45000.0, "lower": 44000.0},
        ma={"ma7": 44800.0, "ma25": 44500.0, "ma99": 43000.0}
    )
    response = AnalyzeResponse(
        analysis_report="# Test Report",
        indicators=indicators
    )
    assert response.analysis_report == "# Test Report"
    assert response.indicators.current_price == 45000.0


def test_analyze_request_json_parsing():
    """Test AnalyzeRequest JSON parsing"""
    json_data = {"symbol": "ETH/USDT", "interval": "4h"}
    request = AnalyzeRequest(**json_data)
    assert request.symbol == "ETH/USDT"
    assert request.interval == "4h"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
