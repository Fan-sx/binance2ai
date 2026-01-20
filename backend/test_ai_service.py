"""
Unit tests for AI Analysis Service
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from services.ai_service import AIAnalysisService, AIServiceError
from openai import OpenAIError, APITimeoutError


@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-api-key'})
def test_ai_service_initialization():
    """Test AIAnalysisService initialization"""
    service = AIAnalysisService()
    assert service.api_key == 'test-api-key'
    assert service.model == 'gpt-4o'


def test_ai_service_initialization_no_api_key():
    """Test AIAnalysisService initialization without API key"""
    with patch.dict('os.environ', {}, clear=True):
        with pytest.raises(AIServiceError) as exc_info:
            AIAnalysisService()
        assert "API 密钥未配置" in str(exc_info.value)


@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-api-key'})
@patch('services.ai_service.OpenAI')
def test_build_prompt(mock_openai):
    """Test prompt building"""
    service = AIAnalysisService()
    
    indicators = {
        'rsi': 65.4,
        'macd': {'macd': 120.5, 'signal': 110.3, 'histogram': 10.2},
        'bollinger': {'upper': 46000.0, 'middle': 45000.0, 'lower': 44000.0},
        'ma': {'ma7': 44800.0, 'ma25': 44500.0, 'ma99': 43000.0}
    }
    
    prompt = service._build_prompt("BTC/USDT", 45000.0, indicators)
    
    # Check that prompt contains all required information
    assert "BTC/USDT" in prompt
    assert "45,000" in prompt or "45000" in prompt  # Price with or without comma
    assert "65.4" in prompt  # RSI
    assert "120.5" in prompt  # MACD
    assert "46,000" in prompt or "46000" in prompt  # Bollinger upper
    assert "44,800" in prompt or "44800" in prompt  # MA7



@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-api-key'})
@patch('services.ai_service.OpenAI')
def test_generate_analysis_success(mock_openai_class):
    """Test successful analysis generation"""
    # Mock OpenAI client and response
    mock_client = Mock()
    mock_openai_class.return_value = mock_client
    
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message.content = "# 市场分析\n\n这是一个测试分析报告。"
    
    mock_client.chat.completions.create.return_value = mock_response
    
    service = AIAnalysisService()
    
    indicators = {
        'rsi': 65.4,
        'macd': {'macd': 120.5, 'signal': 110.3, 'histogram': 10.2},
        'bollinger': {'upper': 46000.0, 'middle': 45000.0, 'lower': 44000.0},
        'ma': {'ma7': 44800.0, 'ma25': 44500.0, 'ma99': 43000.0}
    }
    
    result = service.generate_analysis("BTC/USDT", 45000.0, indicators)
    
    assert isinstance(result, str)
    assert "市场分析" in result
    assert mock_client.chat.completions.create.called


@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-api-key'})
@patch('services.ai_service.OpenAI')
def test_generate_analysis_timeout(mock_openai_class):
    """Test analysis generation with timeout"""
    mock_client = Mock()
    mock_openai_class.return_value = mock_client
    
    mock_client.chat.completions.create.side_effect = APITimeoutError("Request timeout")
    
    service = AIAnalysisService()
    
    indicators = {'rsi': 65.4, 'macd': {}, 'bollinger': {}, 'ma': {}}
    
    with pytest.raises(AIServiceError) as exc_info:
        service.generate_analysis("BTC/USDT", 45000.0, indicators)
    
    assert "超时" in str(exc_info.value)


@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-api-key'})
@patch('services.ai_service.OpenAI')
def test_generate_analysis_api_error(mock_openai_class):
    """Test analysis generation with API error"""
    mock_client = Mock()
    mock_openai_class.return_value = mock_client
    
    mock_client.chat.completions.create.side_effect = OpenAIError("API error")
    
    service = AIAnalysisService()
    
    indicators = {'rsi': 65.4, 'macd': {}, 'bollinger': {}, 'ma': {}}
    
    with pytest.raises(AIServiceError) as exc_info:
        service.generate_analysis("BTC/USDT", 45000.0, indicators)
    
    assert "OpenAI API 错误" in str(exc_info.value)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])



@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-api-key', 'OPENAI_BASE_URL': 'https://custom-api.com/v1'})
@patch('services.ai_service.OpenAI')
def test_ai_service_custom_base_url(mock_openai):
    """Test AIAnalysisService initialization with custom base URL"""
    service = AIAnalysisService()
    
    # Verify OpenAI was called with custom base_url
    mock_openai.assert_called_once()
    call_kwargs = mock_openai.call_args[1]
    assert 'base_url' in call_kwargs
    assert call_kwargs['base_url'] == 'https://custom-api.com/v1'
    assert call_kwargs['api_key'] == 'test-api-key'


@patch.dict('os.environ', {'OPENAI_API_KEY': 'test-api-key'})
@patch('services.ai_service.OpenAI')
def test_ai_service_default_base_url(mock_openai):
    """Test AIAnalysisService initialization without custom base URL"""
    service = AIAnalysisService()
    
    # Verify OpenAI was called without base_url (using default)
    mock_openai.assert_called_once()
    call_kwargs = mock_openai.call_args[1]
    # When no OPENAI_BASE_URL is set, base_url should not be in kwargs
    assert 'base_url' not in call_kwargs or call_kwargs.get('base_url') is None
