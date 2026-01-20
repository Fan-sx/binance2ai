"""
Pydantic models for request and response validation
"""
from typing import Optional, Dict
from pydantic import BaseModel, Field, ConfigDict


class KlineRequest(BaseModel):
    """
    Request model for K-line data endpoint
    """
    symbol: str = Field(
        ..., 
        pattern=r"^[A-Z]+/[A-Z]+$",
        description="Trading pair symbol (e.g., BTC/USDT, ETH/USDT)"
    )
    interval: str = Field(
        ..., 
        pattern=r"^(1m|5m|15m|30m|1h|2h|4h|6h|12h|1d|3d|1w)$",
        description="Time interval for K-line data"
    )
    limit: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Number of K-lines to fetch (1-1000)"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "symbol": "BTC/USDT",
                "interval": "1h",
                "limit": 100
            }
        }
    )


class KlineData(BaseModel):
    """
    Model for single K-line data point
    """
    timestamp: int = Field(..., description="Timestamp in milliseconds")
    open: float = Field(..., description="Opening price")
    high: float = Field(..., description="Highest price")
    low: float = Field(..., description="Lowest price")
    close: float = Field(..., description="Closing price")
    volume: float = Field(..., description="Trading volume")


class KlineResponse(BaseModel):
    """
    Response model for K-line data endpoint
    """
    symbol: str = Field(..., description="Trading pair symbol")
    interval: str = Field(..., description="Time interval")
    data: list[KlineData] = Field(..., description="K-line data array")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "symbol": "BTC/USDT",
                "interval": "1h",
                "data": [
                    {
                        "timestamp": 1638316800000,
                        "open": 45000.0,
                        "high": 45500.0,
                        "low": 44800.0,
                        "close": 45200.0,
                        "volume": 1234.56
                    }
                ]
            }
        }
    )


class AnalyzeRequest(BaseModel):
    """
    Request model for analysis endpoint
    Validates: Requirements 5.2
    """
    symbol: str = Field(
        ..., 
        pattern=r"^[A-Z]+/[A-Z]+$",
        description="Trading pair symbol (e.g., BTC/USDT, ETH/USDT)"
    )
    interval: str = Field(
        ..., 
        pattern=r"^(1m|5m|15m|30m|1h|2h|4h|6h|12h|1d|3d|1w)$",
        description="Time interval for K-line data (1m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 1d, 3d, 1w)"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "symbol": "BTC/USDT",
                "interval": "1h"
            }
        }
    )


class IndicatorData(BaseModel):
    """
    Model for technical indicator data
    Validates: Requirements 5.4
    """
    current_price: float = Field(..., description="Current market price")
    rsi: Optional[float] = Field(None, description="RSI indicator value")
    macd: Dict[str, float] = Field(
        ..., 
        description="MACD indicator values (macd, signal, histogram)"
    )
    bollinger: Dict[str, float] = Field(
        ..., 
        description="Bollinger Bands values (upper, middle, lower)"
    )
    ma: Dict[str, float] = Field(
        ..., 
        description="Moving average values (ma7, ma25, ma99)"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "current_price": 45000.0,
                "rsi": 65.4,
                "macd": {
                    "macd": 120.5,
                    "signal": 110.3,
                    "histogram": 10.2
                },
                "bollinger": {
                    "upper": 46000.0,
                    "middle": 45000.0,
                    "lower": 44000.0
                },
                "ma": {
                    "ma7": 44800.0,
                    "ma25": 44500.0,
                    "ma99": 43000.0
                }
            }
        }
    )


class AnalyzeResponse(BaseModel):
    """
    Response model for analysis endpoint
    Validates: Requirements 5.3, 5.4
    """
    analysis_report: str = Field(
        ..., 
        description="AI-generated analysis report in Markdown format"
    )
    indicators: IndicatorData = Field(
        ..., 
        description="Technical indicator data"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "analysis_report": "# Market Analysis\n\n## Current Situation\n...",
                "indicators": {
                    "current_price": 45000.0,
                    "rsi": 65.4,
                    "macd": {
                        "macd": 120.5,
                        "signal": 110.3,
                        "histogram": 10.2
                    },
                    "bollinger": {
                        "upper": 46000.0,
                        "middle": 45000.0,
                        "lower": 44000.0
                    },
                    "ma": {
                        "ma7": 44800.0,
                        "ma25": 44500.0,
                        "ma99": 43000.0
                    }
                }
            }
        }
    )
