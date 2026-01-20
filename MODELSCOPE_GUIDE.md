# ModelScope API 配置指南

## 当前问题

错误信息：`Model id : ZhipuAI/GLM-4.6 , has no provider supported`

这表示 ModelScope 不支持该模型 ID 格式。

## 解决方案

### 1. 检查 ModelScope 支持的模型

访问 ModelScope 文档查看支持的模型列表：
https://www.modelscope.cn/docs

### 2. 常见的 ModelScope 模型格式

ModelScope 可能使用不同的模型命名格式，例如：
- `glm-4` (而不是 `ZhipuAI/GLM-4.6`)
- `qwen-turbo`
- `qwen-plus`
- `qwen-max`

### 3. 更新配置

编辑 `.env` 文件：

```bash
# 尝试使用简化的模型名称
OPENAI_MODEL=glm-4

# 或者使用其他支持的模型
OPENAI_MODEL=qwen-turbo
```

### 4. 重启服务

```bash
docker-compose restart backend
```

### 5. 测试

```bash
powershell -ExecutionPolicy Bypass -File test_api.ps1
```

## 备选方案

如果 ModelScope 不支持该模型，可以考虑：

1. **使用其他 ModelScope 支持的模型**
2. **切换到其他 API 提供商**：
   - OpenAI 官方
   - Azure OpenAI
   - 其他兼容 OpenAI API 的服务

## 当前配置

```
OPENAI_API_KEY=ms-8d3ab036-9d17-443d-8f17-77d12c2e26c6
OPENAI_MODEL=ZhipuAI/GLM-4.6  # ❌ 不支持
OPENAI_BASE_URL=https://api-inference.modelscope.cn/v1
```

## 建议配置

```
OPENAI_API_KEY=ms-8d3ab036-9d17-443d-8f17-77d12c2e26c6
OPENAI_MODEL=glm-4  # ✅ 尝试简化格式
OPENAI_BASE_URL=https://api-inference.modelscope.cn/v1
```

或

```
OPENAI_API_KEY=ms-8d3ab036-9d17-443d-8f17-77d12c2e26c6
OPENAI_MODEL=qwen-turbo  # ✅ 使用通义千问
OPENAI_BASE_URL=https://api-inference.modelscope.cn/v1
```
