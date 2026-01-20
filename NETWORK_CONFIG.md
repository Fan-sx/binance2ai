# 网络配置指南

## 问题：修改 VITE_API_URL 后前端仍使用旧地址

### 原因

`VITE_API_URL` 是一个**构建时环境变量**，它在前端构建过程中被嵌入到 JavaScript 代码中。因此，修改 `.env` 文件后，必须重新构建前端容器才能生效。

### 解决方案

#### 1. 修改 `.env` 文件

```bash
# 设置为你的局域网 IP 地址
VITE_API_URL=http://192.168.66.99:8000
```

#### 2. 重新构建前端

```bash
# 停止前端容器
docker-compose stop frontend

# 重新构建（使用 --no-cache 确保完全重新构建）
docker-compose build --no-cache frontend

# 启动前端容器
docker-compose up -d frontend
```

或者一条命令：

```bash
docker-compose stop frontend && docker-compose build --no-cache frontend && docker-compose up -d frontend
```

#### 3. 验证配置

```bash
# 检查 docker-compose 配置
docker-compose config | grep VITE_API_URL

# 应该显示：
# VITE_API_URL: http://192.168.66.99:8000
```

## 配置说明

### 本地开发

```bash
VITE_API_URL=http://localhost:8000
```

- 前端访问：http://localhost
- 后端 API：http://localhost:8000

### 局域网访问

```bash
VITE_API_URL=http://192.168.66.99:8000
```

- 前端访问：http://192.168.66.99 或 http://localhost
- 后端 API：http://192.168.66.99:8000

### 生产环境

```bash
VITE_API_URL=https://api.yourdomain.com
```

- 前端访问：https://yourdomain.com
- 后端 API：https://api.yourdomain.com

## 架构说明

```
┌─────────────┐
│   浏览器     │
└──────┬──────┘
       │ 访问前端
       ▼
┌─────────────┐
│  Nginx      │ (端口 80)
│  (前端)     │
└──────┬──────┘
       │ API 请求 (VITE_API_URL)
       ▼
┌─────────────┐
│  FastAPI    │ (端口 8000)
│  (后端)     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  币安 API   │
└─────────────┘
```

## 常见问题

### Q: 为什么修改 .env 后前端还是用旧地址？

A: 因为 `VITE_API_URL` 是构建时变量，需要重新构建前端容器。

### Q: 如何确认前端使用的 API URL？

A: 打开浏览器开发者工具（F12），查看 Network 标签页，观察 API 请求的目标地址。

### Q: 局域网其他设备无法访问怎么办？

A: 确保：
1. 防火墙允许 80 和 8000 端口
2. Docker 容器正常运行：`docker-compose ps`
3. 后端可以从局域网访问：`curl http://192.168.66.99:8000/health`

### Q: 可以在运行时修改 API URL 吗？

A: 不可以。Vite 的环境变量在构建时就被替换成了实际值。如果需要运行时配置，需要使用其他方案（如配置文件或 window 对象）。

## 快速命令参考

```bash
# 查看当前配置
docker-compose config | grep VITE_API_URL

# 重新构建所有服务
docker-compose build

# 重新构建并启动
docker-compose up -d --build

# 查看容器状态
docker-compose ps

# 查看前端日志
docker logs crypto-ai-analyst-frontend

# 查看后端日志
docker logs crypto-ai-analyst-backend

# 测试后端健康检查
curl http://192.168.66.99:8000/health

# 测试 K 线数据端点
curl -X POST http://192.168.66.99:8000/api/kline \
  -H "Content-Type: application/json" \
  -d '{"symbol":"BTC/USDT","interval":"1h","limit":10}'
```

## 开发建议

1. **本地开发**：使用 `localhost`，无需重新构建
2. **局域网测试**：使用局域网 IP，需要重新构建
3. **生产部署**：使用域名，在 CI/CD 中自动构建

## 相关文件

- `.env` - 环境变量配置
- `docker-compose.yml` - Docker 编排配置
- `frontend/Dockerfile` - 前端构建配置
- `frontend/vite.config.js` - Vite 配置
- `frontend/src/App.vue` - API 调用代码
