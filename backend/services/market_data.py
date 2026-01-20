"""
Market Data Service for fetching K-line data from Binance
Validates: Requirements 2.1, 2.2, 2.3, 2.4, 8.1
"""
import ccxt
import pandas as pd
import requests
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class MarketDataError(Exception):
    """Custom exception for market data fetching errors"""
    pass


class MarketDataService:
    """
    Service for fetching market data from Binance exchange
    """
    
    def __init__(self):
        """Initialize Binance client using ccxt"""
        try:
            # Initialize Binance client without API keys (public API only)
            # Force use spot market to avoid futures API
            self.exchange = ccxt.binance({
                'enableRateLimit': True,
                'timeout': 30000,  # 30 seconds timeout
                'options': {
                    'defaultType': 'spot',  # Force spot market
                    'adjustForTimeDifference': True,
                },
                'urls': {
                    'api': {
                        'public': 'https://api.binance.com/api/v3',
                        'private': 'https://api.binance.com/api/v3',
                    }
                }
            })
            logger.info("Binance client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Binance client: {str(e)}")
            raise MarketDataError(f"无法初始化币安客户端: {str(e)}")
    
    def _fetch_ohlcv_direct(
        self,
        symbol: str,
        interval: str,
        limit: int = 100
    ) -> pd.DataFrame:
        """
        Fetch OHLCV data directly from Binance API using requests
        This is a fallback method when ccxt fails
        """
        try:
            # Convert symbol format: BTC/USDT -> BTCUSDT
            binance_symbol = symbol.replace('/', '')
            
            # Call Binance API directly
            url = 'https://api.binance.com/api/v3/klines'
            params = {
                'symbol': binance_symbol,
                'interval': interval,
                'limit': limit
            }
            
            logger.info(f"Fetching K-lines directly from Binance API: {url}")
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if not data:
                raise MarketDataError(f"未获取到 {symbol} 的数据")
            
            # Convert to DataFrame
            # Binance API returns: [timestamp, open, high, low, close, volume, ...]
            df = pd.DataFrame(data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_volume', 'trades', 'taker_buy_base',
                'taker_buy_quote', 'ignore'
            ])
            
            # Keep only needed columns
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
            # Convert types
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            logger.info(f"Successfully fetched {len(df)} K-lines using direct API")
            return df
            
        except requests.RequestException as e:
            error_msg = f"直接 API 请求失败: {str(e)}"
            logger.error(error_msg)
            raise MarketDataError(error_msg)
        except Exception as e:
            error_msg = f"数据处理失败: {str(e)}"
            logger.error(error_msg)
            raise MarketDataError(error_msg)
    
    def fetch_ohlcv(
        self, 
        symbol: str, 
        interval: str, 
        limit: int = 100
    ) -> pd.DataFrame:
        """
        Fetch OHLCV (K-line) data from Binance
        
        Args:
            symbol: Trading pair symbol (e.g., "BTC/USDT")
            interval: Time interval (e.g., "15m", "1h", "4h", "1d")
            limit: Number of K-lines to fetch (default: 100)
        
        Returns:
            DataFrame with columns: timestamp, open, high, low, close, volume
        
        Raises:
            MarketDataError: When data fetching fails
        
        Validates: Requirements 2.1, 2.2, 2.3, 2.4, 8.1
        """
        # Try direct API first (more reliable in Docker)
        try:
            logger.info(f"Fetching {limit} K-lines for {symbol} with interval {interval}")
            return self._fetch_ohlcv_direct(symbol, interval, limit)
        except MarketDataError as e:
            logger.warning(f"Direct API failed, trying ccxt: {str(e)}")
            # Fallback to ccxt if direct API fails
            pass
        
        # Fallback to ccxt
        try:
            logger.info(f"Trying ccxt for {symbol}")
            
            # Fetch OHLCV data from Binance
            # ccxt returns: [[timestamp, open, high, low, close, volume], ...]
            ohlcv = self.exchange.fetch_ohlcv(
                symbol=symbol,
                timeframe=interval,
                limit=limit
            )
            
            if not ohlcv:
                raise MarketDataError(f"未获取到 {symbol} 的数据")
            
            # Convert to DataFrame
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            
            # Convert timestamp to datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            logger.info(f"Successfully fetched {len(df)} K-lines for {symbol} using ccxt")
            
            return df
            
        except ccxt.NetworkError as e:
            error_msg = f"网络错误，无法连接到币安服务器: {str(e)}"
            logger.error(error_msg)
            raise MarketDataError(error_msg)
        
        except ccxt.ExchangeError as e:
            error_msg = f"币安交易所错误: {str(e)}"
            logger.error(error_msg)
            raise MarketDataError(error_msg)
        
        except ccxt.BaseError as e:
            error_msg = f"CCXT 库错误: {str(e)}"
            logger.error(error_msg)
            raise MarketDataError(error_msg)
        
        except Exception as e:
            error_msg = f"获取市场数据时发生未知错误: {str(e)}"
            logger.error(error_msg)
            raise MarketDataError(error_msg)
