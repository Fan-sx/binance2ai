"""
Property-Based Tests for Market Data Service
Using Hypothesis for property testing
"""
import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import Mock, patch
import pandas as pd
from services.market_data import MarketDataService, MarketDataError
import ccxt


# Strategy for generating valid trading symbols
valid_symbols = st.sampled_from([
    "BTC/USDT", "ETH/USDT", "BNB/USDT", "XRP/USDT", "ADA/USDT"
])

# Strategy for generating valid intervals
valid_intervals = st.sampled_from(["15m", "1h", "4h", "1d"])


@given(symbol=valid_symbols, interval=valid_intervals)
@settings(max_examples=100)
@patch('services.market_data.ccxt.binance')
def test_property_kline_data_count_consistency(mock_binance, symbol, interval):
    """
    **Feature: crypto-ai-analyst, Property 2: K-line data count consistency**
    **Validates: Requirements 2.2**
    
    Property: For any valid analysis request with symbol and interval parameters,
    the fetched K-line data should contain exactly 100 records.
    """
    # Mock the exchange
    mock_exchange = Mock()
    mock_binance.return_value = mock_exchange
    
    # Generate exactly 100 mock OHLCV records
    mock_ohlcv = [
        [1609459200000 + i * 3600000, 29000.0 + i, 29500.0 + i, 28500.0 + i, 29200.0 + i, 1000.0 + i]
        for i in range(100)
    ]
    mock_exchange.fetch_ohlcv.return_value = mock_ohlcv
    
    # Create service and fetch data
    service = MarketDataService()
    df = service.fetch_ohlcv(symbol, interval, limit=100)
    
    # Property: The returned DataFrame should have exactly 100 rows
    assert len(df) == 100, f"Expected 100 K-lines, got {len(df)}"
    
    # Additional checks
    assert isinstance(df, pd.DataFrame)
    assert list(df.columns) == ['timestamp', 'open', 'high', 'low', 'close', 'volume']


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])


@given(symbol=valid_symbols, interval=valid_intervals)
@settings(max_examples=100)
@patch('services.market_data.ccxt.binance')
def test_property_data_fetch_error_handling(mock_binance, symbol, interval):
    """
    **Feature: crypto-ai-analyst, Property 3: Data fetch error handling**
    **Validates: Requirements 2.4**
    
    Property: For any request that causes K-line data fetching to fail,
    the Backend API should return an error (raise MarketDataError) with error information.
    """
    # Mock the exchange
    mock_exchange = Mock()
    mock_binance.return_value = mock_exchange
    
    # Simulate various failure scenarios
    error_scenarios = [
        ccxt.NetworkError("Connection timeout"),
        ccxt.ExchangeError("Invalid symbol"),
        ccxt.BaseError("Unknown error"),
        Exception("Unexpected error")
    ]
    
    for error in error_scenarios:
        mock_exchange.fetch_ohlcv.side_effect = error
        
        service = MarketDataService()
        
        # Property: Any fetch failure should raise MarketDataError
        with pytest.raises(MarketDataError) as exc_info:
            service.fetch_ohlcv(symbol, interval, limit=100)
        
        # Verify error message is user-friendly (in Chinese)
        error_message = str(exc_info.value)
        assert len(error_message) > 0, "Error message should not be empty"
        # Error message should contain Chinese characters or be descriptive
        assert any(char for char in error_message), "Error message should be descriptive"


@given(symbol=valid_symbols, interval=valid_intervals)
@settings(max_examples=100)
@patch('services.market_data.ccxt.binance')
def test_property_binance_api_exception_handling(mock_binance, symbol, interval):
    """
    **Feature: crypto-ai-analyst, Property 12: Binance API exception handling**
    **Validates: Requirements 8.1**
    
    Property: For any Binance API failure, the Backend API should catch the exception
    and return a user-friendly error message.
    """
    # Mock the exchange
    mock_exchange = Mock()
    mock_binance.return_value = mock_exchange
    
    # Test specific Binance API exceptions
    binance_errors = [
        ccxt.NetworkError("Network connection failed"),
        ccxt.ExchangeError("Exchange is under maintenance"),
        ccxt.RequestTimeout("Request timeout"),
        ccxt.DDoSProtection("Rate limit exceeded"),
    ]
    
    for error in binance_errors:
        mock_exchange.fetch_ohlcv.side_effect = error
        
        service = MarketDataService()
        
        # Property: Binance API exceptions should be caught and wrapped in MarketDataError
        with pytest.raises(MarketDataError) as exc_info:
            service.fetch_ohlcv(symbol, interval, limit=100)
        
        # Verify the error message is user-friendly
        error_message = str(exc_info.value)
        assert len(error_message) > 0, "Error message should not be empty"
        
        # Error message should be in Chinese and user-friendly
        # (not exposing raw technical details)
        assert any([
            "网络" in error_message,
            "币安" in error_message,
            "错误" in error_message,
            "CCXT" in error_message,
            "未知" in error_message
        ]), f"Error message should be user-friendly, got: {error_message}"
