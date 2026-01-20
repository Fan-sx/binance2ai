#!/bin/bash

# Crypto AI Analyst - Deployment Test Script

echo "🧪 测试部署状态"
echo "======================================"
echo ""

# Test backend health
echo "1️⃣  测试后端健康检查..."
backend_health=$(curl -s http://localhost:8000/health)
if [ $? -eq 0 ]; then
    echo "✅ 后端服务正常: $backend_health"
else
    echo "❌ 后端服务异常"
    exit 1
fi

echo ""

# Test backend root
echo "2️⃣  测试后端根路径..."
backend_root=$(curl -s http://localhost:8000/)
if [ $? -eq 0 ]; then
    echo "✅ 后端根路径正常"
else
    echo "❌ 后端根路径异常"
    exit 1
fi

echo ""

# Test frontend
echo "3️⃣  测试前端服务..."
frontend_status=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/)
if [ "$frontend_status" = "200" ]; then
    echo "✅ 前端服务正常 (HTTP $frontend_status)"
else
    echo "❌ 前端服务异常 (HTTP $frontend_status)"
    exit 1
fi

echo ""
echo "======================================"
echo "✨ 所有服务运行正常！"
echo ""
echo "📱 访问地址:"
echo "  - 前端: http://localhost"
echo "  - 后端 API: http://localhost:8000"
echo "  - API 文档: http://localhost:8000/docs"
echo ""
echo "🔍 查看日志:"
echo "  - 后端: docker logs crypto-ai-analyst-backend"
echo "  - 前端: docker logs crypto-ai-analyst-frontend"
echo ""
echo "🛑 停止服务:"
echo "  docker-compose down"
