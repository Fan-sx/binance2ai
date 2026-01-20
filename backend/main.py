"""
FastAPI Main Application
Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 8.4
"""
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models.schemas import (
    AnalyzeRequest, 
    AnalyzeResponse, 
    IndicatorData,
    KlineRequest,
    KlineResponse,
    KlineData
)
from services import (
    MarketDataService, 
    MarketDataError,
    IndicatorCalculator,
    IndicatorCalculationError,
    AIAnalysisService,
    AIServiceError
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="Crypto AI Analyst",
    description="AI-powered cryptocurrency trading analysis API",
    version="1.0.0"
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services (will be created on first use)
market_data_service = None
ai_service = None


def get_market_data_service():
    """Get or create market data service"""
    global market_data_service
    if market_data_service is None:
        market_data_service = MarketDataService()
    return market_data_service


def get_ai_service():
    """Get or create AI service"""
    global ai_service
    if ai_service is None:
        import os
        model = os.getenv("OPENAI_MODEL", "gpt-4o")
        use_mock = os.getenv("USE_MOCK_AI", "false").lower() == "true"
        ai_service = AIAnalysisService(model=model, use_mock=use_mock)
    return ai_service


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Crypto AI Analyst API",
        "version": "1.0.0",
        "endpoints": {
            "kline": "/api/kline",
            "analyze": "/api/analyze"
        }
    }


@app.post("/api/kline", response_model=KlineResponse)
async def get_kline(request: KlineRequest):
    """
    Get K-line data for a trading pair
    
    This endpoint fetches K-line (candlestick) data from Binance API
    
    Args:
        request: KlineRequest containing symbol, interval, and limit
    
    Returns:
        KlineResponse with K-line data array
    
    Raises:
        HTTPException: If data fetch fails
    """
    try:
        logger.info(f"Received K-line request for {request.symbol} with interval {request.interval}")
        
        # Fetch market data
        try:
            service = get_market_data_service()
            df = service.fetch_ohlcv(
                symbol=request.symbol,
                interval=request.interval,
                limit=request.limit
            )
            logger.info(f"Fetched {len(df)} K-lines for {request.symbol}")
        except MarketDataError as e:
            logger.error(f"Market data fetch failed: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))
        
        # Convert DataFrame to response format
        kline_data = []
        for _, row in df.iterrows():
            # Handle timestamp conversion (could be Timestamp object or int)
            timestamp = row['timestamp']
            if hasattr(timestamp, 'value'):
                # pandas Timestamp object
                timestamp_ms = int(timestamp.value / 1_000_000)
            else:
                # Already an integer
                timestamp_ms = int(timestamp)
            
            kline_data.append(KlineData(
                timestamp=timestamp_ms,
                open=float(row['open']),
                high=float(row['high']),
                low=float(row['low']),
                close=float(row['close']),
                volume=float(row['volume'])
            ))
        
        response = KlineResponse(
            symbol=request.symbol,
            interval=request.interval,
            data=kline_data
        )
        
        logger.info(f"K-line data returned successfully for {request.symbol}")
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Catch any unexpected errors
        logger.error(f"Unexpected error fetching K-line data: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"获取 K 线数据失败: {str(e)}"
        )



@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest):
    """
    Analyze cryptocurrency trading pair
    
    This endpoint:
    1. Fetches K-line data from Binance
    2. Calculates technical indicators
    3. Generates AI-powered analysis report
    
    Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 8.4
    """
    try:
        logger.info(f"Received analysis request for {request.symbol} with interval {request.interval}")
        
        # Step 1: Fetch market data
        try:
            service = get_market_data_service()
            df = service.fetch_ohlcv(
                symbol=request.symbol,
                interval=request.interval,
                limit=100
            )
            logger.info(f"Fetched {len(df)} K-lines for {request.symbol}")
        except MarketDataError as e:
            logger.error(f"Market data fetch failed: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))
        
        # Step 2: Calculate technical indicators
        try:
            indicators = IndicatorCalculator.calculate_all_indicators(df)
            extracted = IndicatorCalculator.extract_latest_values(indicators)
            logger.info("Technical indicators calculated successfully")
        except IndicatorCalculationError as e:
            logger.error(f"Indicator calculation failed: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
        
        # Get current price
        current_price = float(df['close'].iloc[-1])
        
        # Prepare indicator data for response
        current_indicators = extracted['current']
        
        # Step 3: Generate AI analysis
        try:
            ai_svc = get_ai_service()
            analysis_report = ai_svc.generate_analysis(
                symbol=request.symbol,
                current_price=current_price,
                indicators=current_indicators
            )
            logger.info("AI analysis generated successfully")
        except AIServiceError as e:
            logger.error(f"AI analysis failed: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
        
        # Prepare response
        indicator_data = IndicatorData(
            current_price=current_price,
            rsi=current_indicators.get('rsi'),
            macd=current_indicators.get('macd', {}),
            bollinger=current_indicators.get('bollinger', {}),
            ma=current_indicators.get('ma', {})
        )
        
        response = AnalyzeResponse(
            analysis_report=analysis_report,
            indicators=indicator_data
        )
        
        logger.info(f"Analysis completed successfully for {request.symbol}")
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Catch any unexpected errors
        logger.error(f"Unexpected error during analysis: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"分析过程中发生未知错误: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
