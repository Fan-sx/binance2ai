# 配置指南

## OpenAI API 配置

### 基本配置

在项目根目录创建 `.env` 文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的配置：

```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o
OPENAI_BASE_URL=https://api.openai.com/v1
```

### 使用场景

#### 1. 使用官方 OpenAI API（默认）

```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o
# OPENAI_BASE_URL 可以不设置，默认使用官方 API
```

#### 2. 使用 API 代理服务

如果你在中国大陆或其他需要代理的地区，可以使用代理服务：

```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o
OPENAI_BASE_URL=https://your-proxy-service.com/v1
```

常见的代理服务：
- OpenAI 代理: `https://api.openai-proxy.com/v1`
- 自建代理: `https://your-domain.com/v1`

#### 3. 使用 Azure OpenAI

```bash
OPENAI_API_KEY=your_azure_api_key
OPENAI_MODEL=gpt-4
OPENAI_BASE_URL=https://your-resource.openai.azure.com/openai/deployments/your-deployment-name
```

注意：Azure OpenAI 的 URL 格式可能需要根据你的部署调整。

#### 4. 使用本地模型服务

如果你使用本地部署的兼容 OpenAI API 的模型服务（如 Ollama、LocalAI、vLLM 等）：

##### Ollama
```bash
OPENAI_API_KEY=ollama  # Ollama 不需要真实的 API key
OPENAI_MODEL=llama2
OPENAI_BASE_URL=http://localhost:11434/v1
```

##### LocalAI
```bash
OPENAI_API_KEY=local
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_BASE_URL=http://localhost:8080/v1
```

##### vLLM
```bash
OPENAI_API_KEY=vllm
OPENAI_MODEL=meta-llama/Llama-2-7b-chat-hf
OPENAI_BASE_URL=http://localhost:8000/v1
```

#### 5. 使用其他兼容服务

任何实现了 OpenAI API 兼容接口的服务都可以使用：

```bash
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=model_name
OPENAI_BASE_URL=https://compatible-service.com/v1
```

## 模型选择

### OpenAI 官方模型

- `gpt-4o`: 最新的 GPT-4 Omni 模型（推荐）
- `gpt-4-turbo`: GPT-4 Turbo 模型
- `gpt-4`: 标准 GPT-4 模型
- `gpt-3.5-turbo`: GPT-3.5 Turbo 模型（更便宜）

### 本地模型

根据你使用的本地服务，模型名称可能不同：

- Ollama: `llama2`, `mistral`, `codellama` 等
- LocalAI: 根据你加载的模型文件
- vLLM: HuggingFace 模型路径

## 验证配置

### 方法 1: 使用 Python 脚本

创建 `test_config.py`:

```python
import os
from dotenv import load_dotenv
from backend.services.ai_service import AIAnalysisService

load_dotenv()

try:
    service = AIAnalysisService()
    print("✅ AI 服务初始化成功")
    print(f"模型: {service.model}")
    print(f"Base URL: {service.base_url or '默认 (OpenAI 官方)'}")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
```

运行：
```bash
python test_config.py
```

### 方法 2: 使用 API 测试

启动后端服务后，使用 curl 测试：

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BTC/USDT",
    "interval": "1h"
  }'
```

## 常见问题

### Q: 如何知道我的配置是否正确？

A: 查看后端日志，启动时会显示：
```
INFO - AI Analysis Service initialized with model: gpt-4o
INFO - Using custom OpenAI base URL: https://your-url.com/v1
```

### Q: 使用代理后仍然无法连接？

A: 检查：
1. 代理服务是否正常运行
2. URL 格式是否正确（必须以 `/v1` 结尾）
3. API Key 是否有效
4. 网络连接是否正常

### Q: 本地模型服务返回错误？

A: 确保：
1. 本地服务已启动并监听正确的端口
2. 模型名称与服务中加载的模型匹配
3. 服务实现了 OpenAI 兼容的 API 接口

### Q: Azure OpenAI 配置不工作？

A: Azure OpenAI 的 URL 格式可能需要特殊处理，请参考 Azure 官方文档确认正确的端点格式。

## 安全建议

1. **不要提交 .env 文件到版本控制**
   - `.env` 已在 `.gitignore` 中
   - 只提交 `.env.example` 作为模板

2. **保护 API Key**
   - 不要在代码中硬编码 API Key
   - 不要在日志中输出 API Key
   - 定期轮换 API Key

3. **使用环境隔离**
   - 开发环境和生产环境使用不同的 API Key
   - 考虑使用密钥管理服务（如 AWS Secrets Manager）

## Docker 部署配置

在 `docker-compose.yml` 中，环境变量会自动从 `.env` 文件读取：

```yaml
services:
  backend:
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - OPENAI_MODEL=${OPENAI_MODEL:-gpt-4o}
      - OPENAI_BASE_URL=${OPENAI_BASE_URL:-https://api.openai.com/v1}
```

如果需要覆盖，可以在启动时指定：

```bash
OPENAI_BASE_URL=https://custom-url.com/v1 docker-compose up -d
```
