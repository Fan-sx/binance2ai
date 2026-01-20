"""
Unit tests for Market Data Service
"""
import pytest
import pandas as pd
from unittest.mock import Mock, patch
from services.market_data import MarketDataService, MarketDataError
import ccxt


def test_market_data_service_initialization():
    """Test MarketDataService initialization"""
    service = MarketDataService()
    assert service.exchange is not None
    assert isinstance(service.exchange, ccxt.binance)


@patch('services.market_data.ccxt.binance')
def test_fetch_ohlcv_success(mock_binance):
    """Test successful OHLCV data fetching"""
    # Mock the exchange
    mock_exchange = Mock()
    mock_binance.return_value = mock_exchange
    
    # Mock OHLCV data
    mock_ohlcv = [
        [1609459200000, 29000.0, 29500.0, 28500.0, 29200.0, 1000.0],
        [1609462800000, 29200.0, 29800.0, 29100.0, 29500.0, 1200.0],
    ]
    mock_exchange.fetch_ohlcv.return_value = mock_ohlcv
    
    service = MarketDataService()
    df = service.fetch_ohlcv("BTC/USDT", "1h", limit=2)
    
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert list(df.columns) == ['timestamp', 'open', 'high', 'low', 'close', 'volume']
    assert df['close'].iloc[0] == 29200.0


@patch('services.market_data.ccxt.binance')
def test_fetch_ohlcv_network_error(mock_binance):
    """Test OHLCV fetching with network error"""
    mock_exchange = Mock()
    mock_binance.return_value = mock_exchange
    mock_exchange.fetch_ohlcv.side_effect = ccxt.NetworkError("Connection failed")
    
    service = MarketDataService()
    
    with pytest.raises(MarketDataError) as exc_info:
        service.fetch_ohlcv("BTC/USDT", "1h")
    
    assert "网络错误" in str(exc_info.value)


@patch('services.market_data.ccxt.binance')
def test_fetch_ohlcv_exchange_error(mock_binance):
    """Test OHLCV fetching with exchange error"""
    mock_exchange = Mock()
    mock_binance.return_value = mock_exchange
    mock_exchange.fetch_ohlcv.side_effect = ccxt.ExchangeError("Invalid symbol")
    
    service = MarketDataService()
    
    with pytest.raises(MarketDataError) as exc_info:
        service.fetch_ohlcv("INVALID/PAIR", "1h")
    
    assert "币安交易所错误" in str(exc_info.value)


@patch('services.market_data.ccxt.binance')
def test_fetch_ohlcv_empty_data(mock_binance):
    """Test OHLCV fetching with empty data"""
    mock_exchange = Mock()
    mock_binance.return_value = mock_exchange
    mock_exchange.fetch_ohlcv.return_value = []
    
    service = MarketDataService()
    
    with pytest.raises(MarketDataError) as exc_info:
        service.fetch_ohlcv("BTC/USDT", "1h")
    
    assert "未获取到" in str(exc_info.value)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
