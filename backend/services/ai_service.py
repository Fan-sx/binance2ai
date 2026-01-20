"""
AI Analysis Service for generating trading analysis reports
Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 8.2
"""
import os
import logging
from typing import Dict, Optional
from openai import OpenAI, OpenAIError, APITimeoutError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """Custom exception for AI service errors"""
    pass


class AIAnalysisService:
    """
    Service for generating AI-powered trading analysis reports
    """
    
    def __init__(
        self, 
        api_key: Optional[str] = None, 
        model: str = "gpt-4o",
        base_url: Optional[str] = None,
        use_mock: bool = False
    ):
        """
        Initialize OpenAI client
        
        Args:
            api_key: OpenAI API key (if None, will use OPENAI_API_KEY env var)
            model: OpenAI model to use (default: gpt-4o)
            base_url: OpenAI API base URL (if None, will use OPENAI_BASE_URL env var or default)
            use_mock: If True, use mock data instead of calling OpenAI API (default: False)
        """
        # Check if mock mode is enabled via environment variable
        env_mock = os.getenv("USE_MOCK_AI", "false")
        logger.info(f"USE_MOCK_AI environment variable: {env_mock}")
        self.use_mock = use_mock or env_mock.lower() == "true"
        logger.info(f"Mock mode enabled: {self.use_mock}")
        
        if self.use_mock:
            logger.info("AI Analysis Service initialized in MOCK mode")
            self.client = None
            self.model = "mock"
            return
        
        try:
            self.api_key = api_key or os.getenv("OPENAI_API_KEY")
            if not self.api_key:
                raise AIServiceError("OpenAI API 密钥未配置，请设置 OPENAI_API_KEY 环境变量")
            
            # Get base URL from parameter or environment variable
            self.base_url = base_url or os.getenv("OPENAI_BASE_URL")
            
            # Initialize OpenAI client with optional base_url
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
                logger.info(f"Using custom OpenAI base URL: {self.base_url}")
            
            self.client = OpenAI(**client_kwargs)
            self.model = model
            logger.info(f"AI Analysis Service initialized with model: {model}")
        except Exception as e:
            logger.error(f"Failed to initialize AI service: {str(e)}")
            raise AIServiceError(f"AI 服务初始化失败: {str(e)}")

    
    def _build_prompt(
        self,
        symbol: str,
        current_price: float,
        indicators: Dict
    ) -> str:
        """
        Build the prompt for OpenAI API
        
        Args:
            symbol: Trading pair symbol
            current_price: Current market price
            indicators: Dictionary containing technical indicators
        
        Returns:
            Formatted prompt string
        
        Validates: Requirements 4.1, 4.2
        """
        # Extract and format indicator values
        rsi = indicators.get('rsi')
        rsi_str = f"{rsi:.2f}" if rsi else 'N/A'
        
        macd = indicators.get('macd', {})
        macd_val = macd.get('macd')
        macd_str = f"{macd_val:.2f}" if isinstance(macd_val, (int, float)) else 'N/A'
        signal_val = macd.get('signal')
        signal_str = f"{signal_val:.2f}" if isinstance(signal_val, (int, float)) else 'N/A'
        hist_val = macd.get('histogram')
        hist_str = f"{hist_val:.2f}" if isinstance(hist_val, (int, float)) else 'N/A'
        
        bollinger = indicators.get('bollinger', {})
        upper_val = bollinger.get('upper')
        upper_str = f"${upper_val:,.2f}" if isinstance(upper_val, (int, float)) else 'N/A'
        middle_val = bollinger.get('middle')
        middle_str = f"${middle_val:,.2f}" if isinstance(middle_val, (int, float)) else 'N/A'
        lower_val = bollinger.get('lower')
        lower_str = f"${lower_val:,.2f}" if isinstance(lower_val, (int, float)) else 'N/A'
        
        ma = indicators.get('ma', {})
        ma7_val = ma.get('ma7')
        ma7_str = f"${ma7_val:,.2f}" if isinstance(ma7_val, (int, float)) else 'N/A'
        ma25_val = ma.get('ma25')
        ma25_str = f"${ma25_val:,.2f}" if isinstance(ma25_val, (int, float)) else 'N/A'
        ma99_val = ma.get('ma99')
        ma99_str = f"${ma99_val:,.2f}" if isinstance(ma99_val, (int, float)) else 'N/A'
        
        prompt = f"""你是一位激进的加密货币合约分析师，专注于短期交易机会。

请基于以下技术指标数据，为 {symbol} 提供详细的交易分析报告。

## 当前市场数据

**交易对**: {symbol}
**当前价格**: ${current_price:,.2f}

## 技术指标

### RSI (相对强弱指标)
- 当前值: {rsi_str}

### MACD (指数平滑异同移动平均线)
- MACD 线: {macd_str}
- 信号线: {signal_str}
- 柱状图: {hist_str}

### 布林带
- 上轨: {upper_str}
- 中轨: {middle_str}
- 下轨: {lower_str}

### 移动平均线
- MA7: {ma7_str}
- MA25: {ma25_str}
- MA99: {ma99_str}

## 分析要求

请以 Markdown 格式提供分析报告，包含以下部分：

1. **市场情绪分析**: 基于技术指标判断当前市场情绪（看涨/看跌/中性）
2. **技术指标解读**: 详细解读各项技术指标的含义和信号
3. **交易决策建议**: 明确给出做多/做空/观望的操作建议，并说明理由
4. **风险管理**: 提供具体的止盈和止损价位建议

请保持分析简洁、专业，并给出明确的操作建议。"""
        
        return prompt

    
    def _generate_mock_analysis(
        self,
        symbol: str,
        current_price: float,
        indicators: Dict
    ) -> str:
        """
        Generate mock analysis report for testing
        
        Args:
            symbol: Trading pair symbol
            current_price: Current market price
            indicators: Dictionary containing technical indicators
        
        Returns:
            Mock Markdown formatted analysis report
        """
        rsi = indicators.get('rsi', 50)
        macd = indicators.get('macd', {})
        bollinger = indicators.get('bollinger', {})
        ma = indicators.get('ma', {})
        
        # Determine market sentiment based on RSI
        if rsi > 70:
            sentiment = "超买"
            sentiment_emoji = "🔴"
            trend = "看跌"
        elif rsi < 30:
            sentiment = "超卖"
            sentiment_emoji = "🟢"
            trend = "看涨"
        else:
            sentiment = "中性"
            sentiment_emoji = "🟡"
            trend = "震荡"
        
        mock_report = f"""# {symbol} 技术分析报告

## 📊 市场情绪分析

{sentiment_emoji} **当前市场情绪**: {sentiment}

基于当前技术指标分析，{symbol} 呈现 **{trend}** 趋势。当前价格为 **${current_price:,.2f}**，市场处于{sentiment}状态。

### 关键观察点

- **RSI 指标**: 当前值为 {rsi:.2f}，{'表明市场超买，可能面临回调压力' if rsi > 70 else '表明市场超卖，可能出现反弹机会' if rsi < 30 else '处于正常区间，市场相对平衡'}
- **价格位置**: 当前价格{'接近布林带上轨，短期上涨空间有限' if current_price > bollinger.get('middle', current_price) else '接近布林带下轨，下跌空间有限'}
- **趋势强度**: {'短期趋势较强' if abs(rsi - 50) > 20 else '趋势不明显，建议观望'}

---

## 🔍 技术指标解读

### 1. RSI (相对强弱指标)

**当前值**: {rsi:.2f}

- **解读**: RSI 是衡量市场超买超卖的重要指标
- **信号**: {'⚠️ 超买警告 - RSI > 70，市场可能过热' if rsi > 70 else '✅ 超卖信号 - RSI < 30，可能出现反弹' if rsi < 30 else '➡️ 中性区间 - 30 < RSI < 70，市场平衡'}
- **建议**: {'考虑逢高减仓或做空' if rsi > 70 else '可以考虑逢低建仓' if rsi < 30 else '等待更明确的信号'}

### 2. MACD (指数平滑异同移动平均线)

**MACD 线**: {macd.get('macd', 0):.2f}  
**信号线**: {macd.get('signal', 0):.2f}  
**柱状图**: {macd.get('histogram', 0):.2f}

- **解读**: MACD 用于判断趋势的强度和方向
- **信号**: {'🟢 金叉信号 - MACD 线上穿信号线，看涨' if macd.get('histogram', 0) > 0 else '🔴 死叉信号 - MACD 线下穿信号线，看跌'}
- **趋势**: {'上升趋势确认' if macd.get('macd', 0) > 0 else '下降趋势确认'}

### 3. 布林带 (Bollinger Bands)

**上轨**: ${bollinger.get('upper', current_price * 1.02):,.2f}  
**中轨**: ${bollinger.get('middle', current_price):,.2f}  
**下轨**: ${bollinger.get('lower', current_price * 0.98):,.2f}

- **解读**: 布林带用于判断价格的波动范围和支撑阻力位
- **当前位置**: 价格{'接近上轨，可能面临阻力' if current_price > bollinger.get('middle', current_price) else '接近下轨，可能获得支撑'}
- **波动性**: {'市场波动性较大，注意风险控制' if (bollinger.get('upper', current_price * 1.02) - bollinger.get('lower', current_price * 0.98)) / current_price > 0.05 else '市场波动性较小，适合区间操作'}

### 4. 移动平均线 (MA)

**MA7**: ${ma.get('ma7', current_price):,.2f}  
**MA25**: ${ma.get('ma25', current_price):,.2f}  
**MA99**: ${ma.get('ma99', current_price):,.2f}

- **短期趋势**: {'看涨 - 价格在 MA7 上方' if current_price > ma.get('ma7', current_price) else '看跌 - 价格在 MA7 下方'}
- **中期趋势**: {'看涨 - 价格在 MA25 上方' if current_price > ma.get('ma25', current_price) else '看跌 - 价格在 MA25 下方'}
- **长期趋势**: {'看涨 - 价格在 MA99 上方' if current_price > ma.get('ma99', current_price) else '看跌 - 价格在 MA99 下方'}

---

## 💡 交易决策建议

### 操作方向

{'🔴 **做空为主**' if rsi > 70 else '🟢 **做多为主**' if rsi < 30 else '🟡 **观望为主**'}

### 理由分析

1. **技术面**: {'多项指标显示超买，短期回调风险较大' if rsi > 70 else '多项指标显示超卖，反弹机会较大' if rsi < 30 else '指标信号不明确，建议等待更好的入场时机'}
2. **趋势判断**: {'短期上涨趋势可能结束，注意反转信号' if rsi > 70 else '短期下跌趋势可能结束，关注反弹机会' if rsi < 30 else '市场处于震荡区间，适合高抛低吸'}
3. **风险收益比**: {'当前位置风险大于收益，不建议追高' if rsi > 70 else '当前位置收益大于风险，可以适量建仓' if rsi < 30 else '风险收益比一般，建议小仓位试探'}

### 具体操作建议
"""
        
        # Add specific operation suggestions based on RSI
        if rsi > 70:
            mock_report += f"""
- **入场点位**: 等待价格回调至 ${current_price * 0.98:,.2f} 附近
- **仓位管理**: 建议使用 20-30% 仓位
- **操作方式**: 分批做空，不要一次性满仓
"""
        elif rsi < 30:
            mock_report += f"""
- **入场点位**: 当前价格 ${current_price:,.2f} 附近可以考虑建仓
- **仓位管理**: 建议使用 20-30% 仓位
- **操作方式**: 分批做多，逢低加仓
"""
        else:
            mock_report += """
- **入场点位**: 等待价格突破关键位置
- **仓位管理**: 建议使用 10-20% 仓位
- **操作方式**: 观望为主，等待明确信号
"""
        
        mock_report += f"""

---

## ⚠️ 风险管理

### 止盈止损设置

**止损价位**: ${current_price * (0.97 if rsi > 70 else 1.03 if rsi < 30 else 0.98):,.2f}  
**止盈目标 1**: ${current_price * (0.95 if rsi > 70 else 1.05 if rsi < 30 else 1.02):,.2f}  
**止盈目标 2**: ${current_price * (0.92 if rsi > 70 else 1.08 if rsi < 30 else 1.04):,.2f}

### 风险提示

1. **市场风险**: 加密货币市场波动剧烈，请严格控制仓位
2. **止损纪律**: 必须设置止损，避免重大损失
3. **资金管理**: 单笔交易风险不超过总资金的 2-3%
4. **情绪控制**: 避免因 FOMO 或恐慌而做出非理性决策

### 关键支撑阻力位

- **强阻力**: ${current_price * 1.05:,.2f}
- **弱阻力**: ${current_price * 1.02:,.2f}
- **弱支撑**: ${current_price * 0.98:,.2f}
- **强支撑**: ${current_price * 0.95:,.2f}

---

## 📝 总结

{symbol} 当前处于 **{sentiment}** 状态，建议 **{trend}** 操作。请严格遵守风险管理原则，设置好止损止盈，控制好仓位。

**免责声明**: 本分析仅供参考，不构成投资建议。加密货币投资有风险，请谨慎决策。

---

*分析时间: 实时数据*  
*分析模式: MOCK 演示模式*
"""
        
        return mock_report
    
    def generate_analysis(
        self,
        symbol: str,
        current_price: float,
        indicators: Dict,
        timeout: int = 30
    ) -> str:
        """
        Generate AI-powered trading analysis report
        
        Args:
            symbol: Trading pair symbol
            current_price: Current market price
            indicators: Dictionary containing technical indicators
            timeout: API call timeout in seconds (default: 30)
        
        Returns:
            Markdown formatted analysis report
        
        Raises:
            AIServiceError: When API call fails or times out
        
        Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 8.2
        """
        # Use mock data if enabled
        if self.use_mock:
            logger.info(f"Generating MOCK analysis for {symbol} at price {current_price}")
            return self._generate_mock_analysis(symbol, current_price, indicators)
        
        try:
            logger.info(f"Generating analysis for {symbol} at price {current_price}")
            
            # Build the prompt
            prompt = self._build_prompt(symbol, current_price, indicators)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的加密货币合约分析师，擅长技术分析和风险管理。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000,
                timeout=timeout
            )
            
            # Extract the analysis report
            analysis_report = response.choices[0].message.content
            
            logger.info(f"Analysis generated successfully for {symbol}")
            return analysis_report
            
        except APITimeoutError as e:
            error_msg = f"OpenAI API 调用超时: {str(e)}"
            logger.error(error_msg)
            raise AIServiceError(error_msg)
        
        except OpenAIError as e:
            error_msg = f"OpenAI API 错误: {str(e)}"
            logger.error(error_msg)
            raise AIServiceError(error_msg)
        
        except Exception as e:
            error_msg = f"AI 分析生成失败: {str(e)}"
            logger.error(error_msg)
            raise AIServiceError(error_msg)
