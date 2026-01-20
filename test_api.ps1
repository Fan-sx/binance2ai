# Crypto AI Analyst API Test Script

Write-Host "🧪 测试 Crypto AI Analyst API" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "1️⃣  测试后端健康检查..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "✅ 健康检查通过: $($health | ConvertTo-Json)" -ForegroundColor Green
} catch {
    Write-Host "❌ 健康检查失败: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "2️⃣  测试分析 API (BTC/USDT 1h)..." -ForegroundColor Yellow
try {
    $body = @{
        symbol = "BTC/USDT"
        interval = "1h"
    } | ConvertTo-Json

    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/analyze" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body `
        -TimeoutSec 60

    Write-Host "✅ 分析成功!" -ForegroundColor Green
    Write-Host "当前价格: $($response.indicators.current_price)" -ForegroundColor Cyan
    Write-Host "RSI: $($response.indicators.rsi)" -ForegroundColor Cyan
    Write-Host "分析报告长度: $($response.analysis_report.Length) 字符" -ForegroundColor Cyan
} catch {
    Write-Host "❌ 分析失败: $_" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "错误详情: $responseBody" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "✅ 测试完成" -ForegroundColor Green
