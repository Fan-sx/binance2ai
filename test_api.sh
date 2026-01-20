#!/bin/bash

echo "🧪 测试 Crypto AI Analyst API"
echo "======================================"
echo ""

echo "1️⃣  测试后端健康检查..."
curl -s http://localhost:8000/health
echo ""
echo ""

echo "2️⃣  测试分析 API (BTC/USDT 1h)..."
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"symbol": "BTC/USDT", "interval": "1h"}' \
  -w "\nHTTP Status: %{http_code}\n"

echo ""
echo "======================================"
echo "✅ 测试完成"
