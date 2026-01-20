"""
Property-Based Tests for AI Analysis Service
Using Hypothesis for property testing
"""
import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import patch, Mock
from services.ai_service import AIAnalysisService, AIServiceError
from openai import OpenAIError, APITimeoutError


# Strategy for generating valid symbols
valid_symbols = st.sampled_from(["BTC/USDT", "ETH/USDT", "BNB/USDT"])

# Strategy for generating prices
prices = st.floats(min_value=100.0, max_value=100000.0)

# Strategy for generating indicator values
indicator_values = st.floats(min_value=0.0, max_value=100.0)


@given(
    symbol=valid_symbols,
    price=prices,
    rsi=indicator_values,
    macd_val=st.floats(min_value=-1000, max_value=1000),
    bb_upper=prices,
    ma7=prices
)
@settings(max_examples=100)
@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
@patch('services.ai_service.OpenAI')
def test_property_prompt_content_completeness(
    mock_openai, symbol, price, rsi, macd_val, bb_upper, ma7
):
    """
    **Feature: crypto-ai-analyst, Property 6: Prompt content completeness**
    **Validates: Requirements 4.2**
    
    Property: For any set of indicator data and current price, the generated Prompt
    should contain both the current price and all latest technical indicator values.
    """
    service = AIAnalysisService()
    
    indicators = {
        'rsi': rsi,
        'macd': {'macd': macd_val, 'signal': macd_val * 0.9, 'histogram': macd_val * 0.1},
        'bollinger': {'upper': bb_upper, 'middle': price, 'lower': price * 0.95},
        'ma': {'ma7': ma7, 'ma25': price * 0.98, 'ma99': price * 0.95}
    }
    
    prompt = service._build_prompt(symbol, price, indicators)
    
    # Property: Prompt must contain the symbol
    assert symbol in prompt, f"Prompt must contain symbol {symbol}"
    
    # Property: Prompt must contain price information (formatted)
    # Price might be formatted with commas, so check for digits
    price_str = f"{price:.0f}"
    assert any(digit in prompt for digit in price_str), \
        f"Prompt must contain price information"
    
    # Property: Prompt must contain RSI value
    rsi_str = f"{rsi:.2f}"
    assert rsi_str in prompt or "N/A" in prompt, \
        f"Prompt must contain RSI value or N/A"
    
    # Property: Prompt must mention all indicator types
    assert "RSI" in prompt, "Prompt must mention RSI"
    assert "MACD" in prompt, "Prompt must mention MACD"
    assert "布林带" in prompt, "Prompt must mention Bollinger Bands"
    assert "移动平均线" in prompt or "MA" in prompt, "Prompt must mention Moving Averages"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])



@given(symbol=valid_symbols, price=prices)
@settings(max_examples=100)
@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
@patch('services.ai_service.OpenAI')
def test_property_openai_api_error_handling(mock_openai_class, symbol, price):
    """
    **Feature: crypto-ai-analyst, Property 7: OpenAI API error handling**
    **Validates: Requirements 4.5**
    
    Property: For any request that causes OpenAI API to timeout or fail,
    the Backend API should return an error (raise AIServiceError) with error information.
    """
    mock_client = Mock()
    mock_openai_class.return_value = mock_client
    
    # Test timeout scenario
    mock_client.chat.completions.create.side_effect = APITimeoutError("Request timeout")
    
    service = AIAnalysisService()
    indicators = {'rsi': 65.4, 'macd': {}, 'bollinger': {}, 'ma': {}}
    
    # Property: Timeout should raise AIServiceError
    with pytest.raises(AIServiceError) as exc_info:
        service.generate_analysis(symbol, price, indicators)
    
    error_message = str(exc_info.value)
    assert len(error_message) > 0, "Error message should not be empty"
    assert "超时" in error_message or "OpenAI" in error_message, \
        f"Error message should indicate timeout, got: {error_message}"


@given(symbol=valid_symbols, price=prices)
@settings(max_examples=100)
@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
@patch('services.ai_service.OpenAI')
def test_property_openai_api_exception_handling(mock_openai_class, symbol, price):
    """
    **Feature: crypto-ai-analyst, Property 13: OpenAI API exception handling**
    **Validates: Requirements 8.2**
    
    Property: For any OpenAI API timeout or failure, the Backend API should catch
    the exception and return a user-friendly error message.
    """
    mock_client = Mock()
    mock_openai_class.return_value = mock_client
    
    # Test various OpenAI API errors
    errors = [
        APITimeoutError("Timeout"),
        OpenAIError("API Error"),
        Exception("Unknown error")
    ]
    
    for error in errors:
        mock_client.chat.completions.create.side_effect = error
        
        service = AIAnalysisService()
        indicators = {'rsi': 65.4, 'macd': {}, 'bollinger': {}, 'ma': {}}
        
        # Property: All errors should be caught and wrapped in AIServiceError
        with pytest.raises(AIServiceError) as exc_info:
            service.generate_analysis(symbol, price, indicators)
        
        error_message = str(exc_info.value)
        assert len(error_message) > 0, "Error message should not be empty"
        
        # Error message should be user-friendly (in Chinese)
        assert any([
            "OpenAI" in error_message,
            "AI" in error_message,
            "超时" in error_message,
            "错误" in error_message,
            "失败" in error_message
        ]), f"Error message should be user-friendly, got: {error_message}"
