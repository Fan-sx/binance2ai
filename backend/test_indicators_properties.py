"""
Property-Based Tests for Indicator Calculator Service
Using Hypothesis for property testing
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
import pandas as pd
import numpy as np
from services.indicators import IndicatorCalculator, IndicatorCalculationError


def generate_price_data(length):
    """Generate realistic price data for testing"""
    np.random.seed()
    base_price = np.random.uniform(1000, 50000)
    prices = base_price + np.cumsum(np.random.randn(length) * base_price * 0.01)
    # Ensure prices are positive
    prices = np.abs(prices)
    return prices


@given(
    length=st.integers(min_value=100, max_value=200),
    period=st.integers(min_value=10, max_value=30),
    std_dev=st.integers(min_value=1, max_value=3)
)
@settings(max_examples=100)
def test_property_bollinger_bands_mathematical_relationship(length, period, std_dev):
    """
    **Feature: crypto-ai-analyst, Property 4: Bollinger Bands mathematical relationship**
    **Validates: Requirements 3.3**
    
    Property: For any calculated Bollinger Bands indicators, the upper band value
    should be greater than the middle band value, and the middle band value should
    be greater than the lower band value (upper > middle > lower).
    """
    # Generate sample data
    close_prices = generate_price_data(length)
    
    df = pd.DataFrame({
        'timestamp': pd.date_range(start='2024-01-01', periods=length, freq='1h'),
        'open': close_prices,
        'high': close_prices * 1.01,
        'low': close_prices * 0.99,
        'close': close_prices,
        'volume': np.random.randint(1000, 10000, length)
    })
    
    # Calculate Bollinger Bands
    bb = IndicatorCalculator.calculate_bollinger(df, period=period, std=std_dev)
    
    # Get the last valid values (skip NaN values at the beginning)
    upper = bb['upper'].dropna()
    middle = bb['middle'].dropna()
    lower = bb['lower'].dropna()
    
    # Ensure we have valid data
    assume(len(upper) > 0 and len(middle) > 0 and len(lower) > 0)
    
    # Property: upper > middle > lower for all valid values
    for i in range(len(upper)):
        upper_val = upper.iloc[i]
        middle_val = middle.iloc[i]
        lower_val = lower.iloc[i]
        
        assert upper_val > middle_val, \
            f"Upper band ({upper_val}) should be > middle band ({middle_val})"
        assert middle_val > lower_val, \
            f"Middle band ({middle_val}) should be > lower band ({lower_val})"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])


@given(length=st.integers(min_value=100, max_value=200))
@settings(max_examples=100)
def test_property_indicator_extraction_completeness(length):
    """
    **Feature: crypto-ai-analyst, Property 5: Indicator extraction completeness**
    **Validates: Requirements 3.5**
    
    Property: For any calculated technical indicators, the extracted data should
    include both the latest and the previous period values for trend analysis.
    """
    # Generate sample data
    close_prices = generate_price_data(length)
    
    df = pd.DataFrame({
        'timestamp': pd.date_range(start='2024-01-01', periods=length, freq='1h'),
        'open': close_prices,
        'high': close_prices * 1.01,
        'low': close_prices * 0.99,
        'close': close_prices,
        'volume': np.random.randint(1000, 10000, length)
    })
    
    # Calculate all indicators
    indicators = IndicatorCalculator.calculate_all_indicators(df)
    
    # Extract latest values
    extracted = IndicatorCalculator.extract_latest_values(indicators)
    
    # Property: Extracted data must have both 'current' and 'previous' keys
    assert 'current' in extracted, "Extracted data must contain 'current' key"
    assert 'previous' in extracted, "Extracted data must contain 'previous' key"
    
    # Property: Both current and previous should contain all indicator types
    required_indicators = ['rsi', 'macd', 'bollinger', 'ma']
    
    for indicator in required_indicators:
        assert indicator in extracted['current'], \
            f"Current values must contain '{indicator}' indicator"
        assert indicator in extracted['previous'], \
            f"Previous values must contain '{indicator}' indicator"
    
    # Property: For nested indicators (macd, bollinger, ma), both current and previous
    # should have the same structure
    for indicator in ['macd', 'bollinger', 'ma']:
        if isinstance(extracted['current'][indicator], dict):
            assert isinstance(extracted['previous'][indicator], dict), \
                f"Previous {indicator} should also be a dict"
            
            # Check that both have the same keys
            current_keys = set(extracted['current'][indicator].keys())
            previous_keys = set(extracted['previous'][indicator].keys())
            assert current_keys == previous_keys, \
                f"Current and previous {indicator} should have the same keys"


@given(
    indicator_type=st.sampled_from(['rsi', 'macd', 'bollinger', 'ma', 'all'])
)
@settings(max_examples=100)
def test_property_indicator_calculation_exception_handling(indicator_type):
    """
    **Feature: crypto-ai-analyst, Property 14: Indicator calculation exception handling**
    **Validates: Requirements 8.3**
    
    Property: For any technical indicator calculation failure, the Backend API
    should catch the exception and return a user-friendly error message.
    """
    # Create invalid DataFrame (missing 'close' column)
    df = pd.DataFrame({
        'timestamp': pd.date_range(start='2024-01-01', periods=10, freq='1h'),
        'open': [100] * 10,
        'high': [110] * 10,
        'low': [90] * 10,
        # Missing 'close' column intentionally
        'volume': [1000] * 10
    })
    
    # Property: All indicator calculations should raise IndicatorCalculationError
    # with user-friendly messages when given invalid data
    
    if indicator_type == 'rsi':
        with pytest.raises(IndicatorCalculationError) as exc_info:
            IndicatorCalculator.calculate_rsi(df)
    elif indicator_type == 'macd':
        with pytest.raises(IndicatorCalculationError) as exc_info:
            IndicatorCalculator.calculate_macd(df)
    elif indicator_type == 'bollinger':
        with pytest.raises(IndicatorCalculationError) as exc_info:
            IndicatorCalculator.calculate_bollinger(df)
    elif indicator_type == 'ma':
        with pytest.raises(IndicatorCalculationError) as exc_info:
            IndicatorCalculator.calculate_ma(df)
    elif indicator_type == 'all':
        with pytest.raises(IndicatorCalculationError) as exc_info:
            IndicatorCalculator.calculate_all_indicators(df)
    
    # Verify error message is user-friendly (in Chinese)
    error_message = str(exc_info.value)
    assert len(error_message) > 0, "Error message should not be empty"
    
    # Error message should contain Chinese characters indicating the error
    assert any([
        "计算失败" in error_message,
        "RSI" in error_message,
        "MACD" in error_message,
        "布林带" in error_message,
        "移动平均线" in error_message,
        "技术指标" in error_message,
        "提取失败" in error_message
    ]), f"Error message should be user-friendly, got: {error_message}"
