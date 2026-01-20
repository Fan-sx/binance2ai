# Crypto AI Analyst

AI 驱动的加密货币合约分析助手 - 基于技术指标和 GPT 模型提供专业的交易分析建议。

## 功能特性

- 📊 **实时市场数据**: 从币安交易所获取最新的 K 线数据
- 📈 **技术指标分析**: 自动计算 RSI、MACD、布林带、移动平均线等关键指标
- 🤖 **AI 智能分析**: 利用 OpenAI GPT 模型生成专业的交易分析报告
- 💡 **交易建议**: 提供明确的做多/做空/观望建议及止盈止损位
- 🎨 **现代化界面**: 基于 Vue 3 + Element Plus 的响应式 Web 界面
- 🐳 **容器化部署**: 支持 Docker 一键部署

## 技术架构

### 后端
- **框架**: FastAPI
- **数据获取**: CCXT (币安 API)
- **技术指标**: TA-Lib / pandas-ta
- **AI 模型**: OpenAI GPT-4o
- **测试**: Pytest + Hypothesis (属性测试)

### 前端
- **框架**: Vue 3 + Vite
- **UI 组件**: Element Plus
- **HTTP 客户端**: Axios
- **Markdown 渲染**: markdown-it

## 快速开始

### 前置要求

- Python 3.10+
- Node.js 18+
- Docker & Docker Compose (可选)
- OpenAI API Key（或兼容的 API 服务）

> 💡 **提示**: 支持使用代理服务、Azure OpenAI、本地模型等。详见 [配置指南](CONFIGURATION.md)

### 方式一：Docker 部署（推荐）

1. 克隆项目
```bash
git clone <repository-url>
cd crypto-ai-analyst
```

2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 OpenAI API Key
```

3. 启动服务
```bash
docker-compose up -d
```

4. 访问应用
- 前端: http://localhost
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs

### 方式二：本地开发

#### 后端设置

1. 进入后端目录
```bash
cd backend
```

2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置环境变量
```bash
export OPENAI_API_KEY=your_api_key_here  # Windows: set OPENAI_API_KEY=your_api_key_here
```

5. 运行后端
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端设置

1. 进入前端目录
```bash
cd frontend
```

2. 安装依赖
```bash
npm install
```

3. 运行开发服务器
```bash
npm run dev
```

4. 访问应用
```
http://localhost:5173
```

## API 使用示例

### 分析请求

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BTC/USDT",
    "interval": "1h"
  }'
```

### 响应示例

```json
{
  "analysis_report": "# 市场分析\n\n## 当前情况\n...",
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
```

## 测试

### 后端测试

```bash
cd backend
pytest -v
```

运行属性测试：
```bash
pytest test_*_properties.py -v
```

### 前端测试

```bash
cd frontend
npm run test
```

## 项目结构

```
crypto-ai-analyst/
├── backend/                 # 后端服务
│   ├── main.py             # FastAPI 主应用
│   ├── models/             # Pydantic 数据模型
│   ├── services/           # 业务逻辑服务
│   │   ├── market_data.py  # 市场数据获取
│   │   ├── indicators.py   # 技术指标计算
│   │   └── ai_service.py   # AI 分析服务
│   ├── test_*.py           # 单元测试
│   ├── test_*_properties.py # 属性测试
│   └── requirements.txt    # Python 依赖
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── App.vue         # 主应用组件
│   │   ├── components/     # Vue 组件
│   │   │   ├── AnalysisForm.vue
│   │   │   ├── IndicatorCards.vue
│   │   │   └── AnalysisReport.vue
│   │   └── main.js         # 入口文件
│   └── package.json        # Node 依赖
├── docker-compose.yml      # Docker Compose 配置
└── README.md              # 项目文档
```

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| OPENAI_API_KEY | OpenAI API 密钥 | 必填 |
| OPENAI_MODEL | OpenAI 模型名称 | gpt-4o |
| OPENAI_BASE_URL | OpenAI API 基础 URL | https://api.openai.com/v1 |
| USE_MOCK_AI | 使用 Mock 模式（演示用） | false |
| VITE_API_URL | 后端 API 地址（构建时） | http://localhost:8000 |

### 配置 API URL（局域网访问）

如果你想让前端通过局域网 IP 访问后端（而不是 localhost），需要修改 `VITE_API_URL` 并重新构建前端：

```bash
# 1. 在 .env 文件中设置你的局域网 IP
VITE_API_URL=http://192.168.1.100:8000

# 2. 重新构建前端容器
docker-compose build frontend
docker-compose up -d frontend
```

**注意**: `VITE_API_URL` 是在构建时（build time）嵌入到前端代码中的，所以修改后必须重新构建。

### 使用 Mock 模式（演示用）

如果你想在没有 OpenAI API 的情况下测试前端界面，可以启用 Mock 模式。Mock 模式会返回一个固定的分析报告，不会调用真实的 AI API：

```bash
# 在 .env 文件中设置
USE_MOCK_AI=true
```

启用 Mock 模式后，系统会根据技术指标生成一个格式化的分析报告，包含：
- 市场情绪分析
- 技术指标解读
- 交易决策建议
- 风险管理建议

这对于前端开发、演示和测试非常有用。

### 使用自定义 API 端点

如果你想使用代理服务器或其他兼容 OpenAI 的 API 服务（如 Azure OpenAI、本地部署的模型等），可以通过设置 `OPENAI_BASE_URL` 环境变量来指定：

```bash
# 使用代理服务
OPENAI_BASE_URL=https://your-proxy.com/v1

# 使用 Azure OpenAI
OPENAI_BASE_URL=https://your-resource.openai.azure.com/openai/deployments/your-deployment

# 使用本地模型服务（如 Ollama、LocalAI 等）
OPENAI_BASE_URL=http://localhost:11434/v1
```

## 故障排除

### Docker 构建失败

**问题**: `pandas-ta` 包找不到
```
ERROR: Could not find a version that satisfies the requirement pandas-ta
```

**解决方案**: 确保 `requirements.txt` 使用 `ta==0.11.0` 而不是 `pandas-ta`

### 前端构建失败

**问题**: Vue 模板语法错误
```
Attribute name cannot contain U+0022 ("), U+0027 (')
```

**解决方案**: 检查 Vue 组件中是否使用了中文引号，替换为英文引号

### 容器无法启动

1. 检查端口是否被占用：
```bash
# Windows
netstat -ano | findstr :8000
netstat -ano | findstr :80

# Linux/Mac
lsof -i :8000
lsof -i :80
```

2. 查看容器日志：
```bash
docker logs crypto-ai-analyst-backend
docker logs crypto-ai-analyst-frontend
```

3. 重新构建：
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### API 调用失败

1. 检查 OpenAI API Key 是否正确配置
2. 检查 OPENAI_BASE_URL 是否可访问
3. 查看后端日志获取详细错误信息

## 注意事项

1. **API 密钥安全**: 请妥善保管你的 OpenAI API 密钥，不要提交到版本控制系统
2. **API 费用**: 使用 OpenAI API 会产生费用，请注意控制使用频率
3. **市场数据**: 使用币安公开 API，无需 API 密钥，但有速率限制
4. **免责声明**: 本工具仅供学习和参考，不构成投资建议，投资有风险

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，请通过 Issue 联系。
