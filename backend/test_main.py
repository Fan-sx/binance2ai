"""
Unit tests for FastAPI Main Application
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import pandas as pd
from main import app


client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@patch('main.get_ai_service')
@patch('main.get_market_data_service')
def test_analyze_endpoint_success(mock_get_market_service, mock_get_ai_service):
    """Test successful analysis request"""
    # Mock market data service
    mock_market_service = Mock()
    mock_df = pd.DataFrame({
        'timestamp': pd.date_range(start='2024-01-01', periods=100, freq='1h'),
        'open': [45000] * 100,
        'high': [45500] * 100,
        'low': [44500] * 100,
        'close': [45000] * 100,
        'volume': [1000] * 100
    })
    mock_market_service.fetch_ohlcv.return_value = mock_df
    mock_get_market_service.return_value = mock_market_service
    
    # Mock AI service
    mock_ai_service = Mock()
    mock_ai_service.generate_analysis.return_value = "# Test Analysis Report"
    mock_get_ai_service.return_value = mock_ai_service
    
    # Make request
    response = client.post(
        "/api/analyze",
        json={"symbol": "BTC/USDT", "interval": "1h"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "analysis_report" in data
    assert "indicators" in data
    assert data["indicators"]["current_price"] == 45000.0


@patch('main.get_market_data_service')
def test_analyze_endpoint_market_data_error(mock_get_market_service):
    """Test analysis with market data error"""
    from services.market_data import MarketDataError
    
    mock_market_service = Mock()
    mock_market_service.fetch_ohlcv.side_effect = MarketDataError("无法获取数据")
    mock_get_market_service.return_value = mock_market_service
    
    response = client.post(
        "/api/analyze",
        json={"symbol": "BTC/USDT", "interval": "1h"}
    )
    
    assert response.status_code == 400
    assert "无法获取数据" in response.json()["detail"]


def test_analyze_endpoint_invalid_symbol():
    """Test analysis with invalid symbol format"""
    response = client.post(
        "/api/analyze",
        json={"symbol": "invalid-symbol", "interval": "1h"}
    )
    
    assert response.status_code == 422  # Validation error


def test_analyze_endpoint_invalid_interval():
    """Test analysis with invalid interval"""
    response = client.post(
        "/api/analyze",
        json={"symbol": "BTC/USDT", "interval": "5m"}
    )
    
    assert response.status_code == 422  # Validation error


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
