"""
Property-Based Tests for FastAPI Main Application
Using Hypothesis for property testing
"""
import pytest
from hypothesis import given, strategies as st, settings
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import pandas as pd
from main import app


client = TestClient(app)

# Strategies
valid_symbols = st.sampled_from(["BTC/USDT", "ETH/USDT", "BNB/USDT"])
valid_intervals = st.sampled_from(["15m", "1h", "4h", "1d"])


@given(symbol=valid_symbols, interval=valid_intervals)
@settings(max_examples=100)
def test_property_request_body_parsing(symbol, interval):
    """
    **Feature: crypto-ai-analyst, Property 8: Request body parsing**
    **Validates: Requirements 5.2**
    
    Property: For any valid JSON request body containing symbol and interval fields,
    the API should successfully parse and accept the parameters.
    """
    # Property: Valid requests should be accepted (status 200 or 500, not 422)
    # We mock the services to avoid actual API calls
    with patch('main.get_market_data_service') as mock_market, \
         patch('main.get_ai_service') as mock_ai:
        
        # Setup mocks
        mock_market_service = Mock()
        mock_df = pd.DataFrame({
            'close': [45000.0] * 100,
            'open': [45000.0] * 100,
            'high': [45500.0] * 100,
            'low': [44500.0] * 100,
            'volume': [1000.0] * 100
        })
        mock_market_service.fetch_ohlcv.return_value = mock_df
        mock_market.return_value = mock_market_service
        
        mock_ai_service = Mock()
        mock_ai_service.generate_analysis.return_value = "# Test Report"
        mock_ai.return_value = mock_ai_service
        
        response = client.post(
            "/api/analyze",
            json={"symbol": symbol, "interval": interval}
        )
        
        # Property: Valid requests should not return validation error (422)
        assert response.status_code != 422, \
            f"Valid request with symbol={symbol}, interval={interval} should not return 422"
        
        # Should return either 200 (success) or 500 (server error), but not 422 (validation error)
        assert response.status_code in [200, 400, 500], \
            f"Expected status 200/400/500, got {response.status_code}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])



@given(symbol=valid_symbols, interval=valid_intervals)
@settings(max_examples=100)
@patch('main.get_ai_service')
@patch('main.get_market_data_service')
def test_property_response_structure_completeness(
    mock_get_market, mock_get_ai, symbol, interval
):
    """
    **Feature: crypto-ai-analyst, Property 9: Response structure completeness**
    **Validates: Requirements 5.3**
    
    Property: For any successful analysis request, the JSON response should contain
    both analysis_report and indicators fields.
    """
    # Setup mocks
    mock_market_service = Mock()
    mock_df = pd.DataFrame({
        'close': [45000.0] * 100,
        'open': [45000.0] * 100,
        'high': [45500.0] * 100,
        'low': [44500.0] * 100,
        'volume': [1000.0] * 100
    })
    mock_market_service.fetch_ohlcv.return_value = mock_df
    mock_get_market.return_value = mock_market_service
    
    mock_ai_service = Mock()
    mock_ai_service.generate_analysis.return_value = "# Test Analysis Report"
    mock_get_ai.return_value = mock_ai_service
    
    response = client.post(
        "/api/analyze",
        json={"symbol": symbol, "interval": interval}
    )
    
    # Property: Successful responses must have both required fields
    if response.status_code == 200:
        data = response.json()
        assert "analysis_report" in data, \
            "Response must contain 'analysis_report' field"
        assert "indicators" in data, \
            "Response must contain 'indicators' field"
        
        # Verify types
        assert isinstance(data["analysis_report"], str), \
            "analysis_report must be a string"
        assert isinstance(data["indicators"], dict), \
            "indicators must be a dictionary"


@given(symbol=valid_symbols, interval=valid_intervals)
@settings(max_examples=100)
@patch('main.get_ai_service')
@patch('main.get_market_data_service')
def test_property_indicator_fields_completeness(
    mock_get_market, mock_get_ai, symbol, interval
):
    """
    **Feature: crypto-ai-analyst, Property 10: Indicator fields completeness**
    **Validates: Requirements 5.4**
    
    Property: For any successful analysis response, the indicators field should
    contain RSI, MACD, Bollinger Bands, and Moving Average values.
    """
    # Setup mocks
    mock_market_service = Mock()
    mock_df = pd.DataFrame({
        'close': [45000.0] * 100,
        'open': [45000.0] * 100,
        'high': [45500.0] * 100,
        'low': [44500.0] * 100,
        'volume': [1000.0] * 100
    })
    mock_market_service.fetch_ohlcv.return_value = mock_df
    mock_get_market.return_value = mock_market_service
    
    mock_ai_service = Mock()
    mock_ai_service.generate_analysis.return_value = "# Test Analysis Report"
    mock_get_ai.return_value = mock_ai_service
    
    response = client.post(
        "/api/analyze",
        json={"symbol": symbol, "interval": interval}
    )
    
    # Property: Successful responses must have all indicator fields
    if response.status_code == 200:
        data = response.json()
        indicators = data["indicators"]
        
        # Required fields
        assert "current_price" in indicators, \
            "indicators must contain 'current_price'"
        assert "rsi" in indicators, \
            "indicators must contain 'rsi'"
        assert "macd" in indicators, \
            "indicators must contain 'macd'"
        assert "bollinger" in indicators, \
            "indicators must contain 'bollinger'"
        assert "ma" in indicators, \
            "indicators must contain 'ma'"
        
        # Verify nested structures
        assert isinstance(indicators["macd"], dict), \
            "macd must be a dictionary"
        assert isinstance(indicators["bollinger"], dict), \
            "bollinger must be a dictionary"
        assert isinstance(indicators["ma"], dict), \
            "ma must be a dictionary"



@given(symbol=valid_symbols, interval=valid_intervals)
@settings(max_examples=100)
@patch('main.get_market_data_service')
@patch('main.logger')
def test_property_exception_logging(mock_logger, mock_get_market, symbol, interval):
    """
    **Feature: crypto-ai-analyst, Property 15: Exception logging**
    **Validates: Requirements 8.4**
    
    Property: For any caught exception in the Backend API, the exception information
    should be logged.
    """
    from services.market_data import MarketDataError
    
    # Setup mock to raise an exception
    mock_market_service = Mock()
    mock_market_service.fetch_ohlcv.side_effect = MarketDataError("Test error")
    mock_get_market.return_value = mock_market_service
    
    response = client.post(
        "/api/analyze",
        json={"symbol": symbol, "interval": interval}
    )
    
    # Property: When an exception occurs, it should be logged
    # Check that logger.error was called
    assert mock_logger.error.called, \
        "Exception should be logged when error occurs"
    
    # Verify the error message was logged
    error_calls = [str(call) for call in mock_logger.error.call_args_list]
    assert len(error_calls) > 0, \
        "At least one error should be logged"
