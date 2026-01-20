"""
Unit tests for Indicator Calculator Service
"""
import pytest
import pandas as pd
import numpy as np
from services.indicators import IndicatorCalculator, IndicatorCalculationError


def create_sample_dataframe(length=100):
    """Create a sample DataFrame with OHLCV data for testing"""
    dates = pd.date_range(start='2024-01-01', periods=length, freq='1h')
    
    # Generate realistic price data
    np.random.seed(42)
    close_prices = 45000 + np.cumsum(np.random.randn(length) * 100)
    
    df = pd.DataFrame({
        'timestamp': dates,
        'open': close_prices + np.random.randn(length) * 50,
        'high': close_prices + np.abs(np.random.randn(length) * 100),
        'low': close_prices - np.abs(np.random.randn(length) * 100),
        'close': close_prices,
        'volume': np.random.randint(1000, 10000, length)
    })
    
    return df


def test_calculate_rsi():
    """Test RSI calculation"""
    df = create_sample_dataframe()
    rsi = IndicatorCalculator.calculate_rsi(df)
    
    assert isinstance(rsi, pd.Series)
    assert len(rsi) == len(df)
    # RSI should be between 0 and 100
    assert rsi.dropna().min() >= 0
    assert rsi.dropna().max() <= 100


def test_calculate_macd():
    """Test MACD calculation"""
    df = create_sample_dataframe()
    macd = IndicatorCalculator.calculate_macd(df)
    
    assert isinstance(macd, dict)
    assert 'macd' in macd
    assert 'signal' in macd
    assert 'histogram' in macd
    
    assert isinstance(macd['macd'], pd.Series)
    assert isinstance(macd['signal'], pd.Series)
    assert isinstance(macd['histogram'], pd.Series)
    
    assert len(macd['macd']) == len(df)


def test_calculate_bollinger():
    """Test Bollinger Bands calculation"""
    df = create_sample_dataframe()
    bb = IndicatorCalculator.calculate_bollinger(df)
    
    assert isinstance(bb, dict)
    assert 'upper' in bb
    assert 'middle' in bb
    assert 'lower' in bb
    
    # Check that upper > middle > lower (for most cases)
    upper_val = bb['upper'].iloc[-1]
    middle_val = bb['middle'].iloc[-1]
    lower_val = bb['lower'].iloc[-1]
    
    assert upper_val > middle_val
    assert middle_val > lower_val


def test_calculate_ma():
    """Test Moving Average calculation"""
    df = create_sample_dataframe()
    ma = IndicatorCalculator.calculate_ma(df)
    
    assert isinstance(ma, dict)
    assert 'ma7' in ma
    assert 'ma25' in ma
    assert 'ma99' in ma
    
    assert isinstance(ma['ma7'], pd.Series)
    assert len(ma['ma7']) == len(df)


def test_extract_latest_values():
    """Test extraction of latest and previous values"""
    df = create_sample_dataframe()
    
    indicators = {
        'rsi': IndicatorCalculator.calculate_rsi(df),
        'macd': IndicatorCalculator.calculate_macd(df),
        'bollinger': IndicatorCalculator.calculate_bollinger(df),
        'ma': IndicatorCalculator.calculate_ma(df)
    }
    
    extracted = IndicatorCalculator.extract_latest_values(indicators)
    
    assert 'current' in extracted
    assert 'previous' in extracted
    
    # Check RSI
    assert 'rsi' in extracted['current']
    assert 'rsi' in extracted['previous']
    assert isinstance(extracted['current']['rsi'], (float, type(None)))
    
    # Check MACD
    assert 'macd' in extracted['current']
    assert isinstance(extracted['current']['macd'], dict)
    assert 'macd' in extracted['current']['macd']
    assert 'signal' in extracted['current']['macd']
    assert 'histogram' in extracted['current']['macd']


def test_calculate_all_indicators():
    """Test calculating all indicators at once"""
    df = create_sample_dataframe()
    
    indicators = IndicatorCalculator.calculate_all_indicators(df)
    
    assert 'rsi' in indicators
    assert 'macd' in indicators
    assert 'bollinger' in indicators
    assert 'ma' in indicators


def test_indicator_calculation_error():
    """Test error handling with invalid data"""
    # Create DataFrame with missing 'close' column
    df = pd.DataFrame({
        'open': [1, 2, 3],
        'high': [2, 3, 4],
        'low': [0.5, 1.5, 2.5]
    })
    
    with pytest.raises(IndicatorCalculationError):
        IndicatorCalculator.calculate_rsi(df)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
