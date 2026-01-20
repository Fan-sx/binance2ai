"""
Technical Indicator Calculator Service
Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5, 8.3
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional
import logging
from ta.momentum import RSIIndicator
from ta.trend import MACD, SMAIndicator
from ta.volatility import BollingerBands

logger = logging.getLogger(__name__)


class IndicatorCalculationError(Exception):
    """Custom exception for indicator calculation errors"""
    pass


class IndicatorCalculator:
    """
    Service for calculating technical indicators
    """
    
    @staticmethod
    def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Calculate RSI (Relative Strength Index) indicator
        
        Args:
            df: DataFrame with 'close' column
            period: RSI period (default: 14)
        
        Returns:
            Series with RSI values
        
        Validates: Requirements 3.1
        """
        try:
            rsi_indicator = RSIIndicator(close=df['close'], window=period)
            return rsi_indicator.rsi()
        except Exception as e:
            logger.error(f"RSI calculation failed: {str(e)}")
            raise IndicatorCalculationError(f"RSI 计算失败: {str(e)}")
    
    @staticmethod
    def calculate_macd(
        df: pd.DataFrame,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9
    ) -> Dict[str, pd.Series]:
        """
        Calculate MACD indicator
        
        Args:
            df: DataFrame with 'close' column
            fast: Fast period (default: 12)
            slow: Slow period (default: 26)
            signal: Signal period (default: 9)
        
        Returns:
            Dictionary with 'macd', 'signal', and 'histogram' Series
        
        Validates: Requirements 3.2
        """
        try:
            macd_indicator = MACD(
                close=df['close'],
                window_slow=slow,
                window_fast=fast,
                window_sign=signal
            )
            
            return {
                'macd': macd_indicator.macd(),
                'signal': macd_indicator.macd_signal(),
                'histogram': macd_indicator.macd_diff()
            }
        except Exception as e:
            logger.error(f"MACD calculation failed: {str(e)}")
            raise IndicatorCalculationError(f"MACD 计算失败: {str(e)}")
    
    @staticmethod
    def calculate_bollinger(
        df: pd.DataFrame,
        period: int = 20,
        std: int = 2
    ) -> Dict[str, pd.Series]:
        """
        Calculate Bollinger Bands indicator
        
        Args:
            df: DataFrame with 'close' column
            period: Period for moving average (default: 20)
            std: Number of standard deviations (default: 2)
        
        Returns:
            Dictionary with 'upper', 'middle', and 'lower' Series
        
        Validates: Requirements 3.3
        """
        try:
            bb_indicator = BollingerBands(
                close=df['close'],
                window=period,
                window_dev=std
            )
            
            return {
                'upper': bb_indicator.bollinger_hband(),
                'middle': bb_indicator.bollinger_mavg(),
                'lower': bb_indicator.bollinger_lband()
            }
        except Exception as e:
            logger.error(f"Bollinger Bands calculation failed: {str(e)}")
            raise IndicatorCalculationError(f"布林带计算失败: {str(e)}")
    
    @staticmethod
    def calculate_ma(
        df: pd.DataFrame,
        periods: list = [7, 25, 99]
    ) -> Dict[str, pd.Series]:
        """
        Calculate Moving Averages
        
        Args:
            df: DataFrame with 'close' column
            periods: List of periods for MA calculation (default: [7, 25, 99])
        
        Returns:
            Dictionary with MA Series for each period (e.g., 'ma7', 'ma25', 'ma99')
        
        Validates: Requirements 3.4
        """
        try:
            result = {}
            for period in periods:
                ma_indicator = SMAIndicator(close=df['close'], window=period)
                result[f'ma{period}'] = ma_indicator.sma_indicator()
            
            return result
        except Exception as e:
            logger.error(f"Moving Average calculation failed: {str(e)}")
            raise IndicatorCalculationError(f"移动平均线计算失败: {str(e)}")
    
    @staticmethod
    def extract_latest_values(indicators: Dict) -> Dict:
        """
        Extract the latest and previous period values from indicators
        
        Args:
            indicators: Dictionary containing indicator Series
        
        Returns:
            Dictionary with 'current' and 'previous' values for each indicator
        
        Validates: Requirements 3.5
        """
        try:
            result = {
                'current': {},
                'previous': {}
            }
            
            for key, series in indicators.items():
                if isinstance(series, pd.Series):
                    # Get the last two values (current and previous)
                    if len(series) >= 2:
                        result['current'][key] = float(series.iloc[-1]) if not pd.isna(series.iloc[-1]) else None
                        result['previous'][key] = float(series.iloc[-2]) if not pd.isna(series.iloc[-2]) else None
                    elif len(series) == 1:
                        result['current'][key] = float(series.iloc[-1]) if not pd.isna(series.iloc[-1]) else None
                        result['previous'][key] = None
                    else:
                        result['current'][key] = None
                        result['previous'][key] = None
                elif isinstance(series, dict):
                    # Handle nested dictionaries (like MACD, Bollinger, MA)
                    result['current'][key] = {}
                    result['previous'][key] = {}
                    for sub_key, sub_series in series.items():
                        if len(sub_series) >= 2:
                            result['current'][key][sub_key] = float(sub_series.iloc[-1]) if not pd.isna(sub_series.iloc[-1]) else None
                            result['previous'][key][sub_key] = float(sub_series.iloc[-2]) if not pd.isna(sub_series.iloc[-2]) else None
                        elif len(sub_series) == 1:
                            result['current'][key][sub_key] = float(sub_series.iloc[-1]) if not pd.isna(sub_series.iloc[-1]) else None
                            result['previous'][key][sub_key] = None
                        else:
                            result['current'][key][sub_key] = None
                            result['previous'][key][sub_key] = None
            
            return result
        except Exception as e:
            logger.error(f"Indicator value extraction failed: {str(e)}")
            raise IndicatorCalculationError(f"指标值提取失败: {str(e)}")
    
    @classmethod
    def calculate_all_indicators(cls, df: pd.DataFrame) -> Dict:
        """
        Calculate all technical indicators at once
        
        Args:
            df: DataFrame with OHLCV data
        
        Returns:
            Dictionary containing all calculated indicators
        
        Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5, 8.3
        """
        try:
            logger.info("Calculating all technical indicators")
            
            indicators = {
                'rsi': cls.calculate_rsi(df),
                'macd': cls.calculate_macd(df),
                'bollinger': cls.calculate_bollinger(df),
                'ma': cls.calculate_ma(df)
            }
            
            logger.info("All indicators calculated successfully")
            return indicators
            
        except IndicatorCalculationError:
            # Re-raise our custom errors
            raise
        except Exception as e:
            logger.error(f"Indicator calculation failed: {str(e)}")
            raise IndicatorCalculationError(f"技术指标计算失败: {str(e)}")
