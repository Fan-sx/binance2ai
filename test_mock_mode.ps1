# Test Mock Mode Script

Write-Host "🧪 测试 Mock 模式" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "1️⃣  检查后端健康状态..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "✅ 后端运行正常" -ForegroundColor Green
} catch {
    Write-Host "❌ 后端未运行: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "2️⃣  测试 Mock 分析 (BTC/USDT)..." -ForegroundColor Yellow
try {
    $body = @{
        symbol = "BTC/USDT"
        interval = "1h"
    } | ConvertTo-Json

    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/analyze" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body `
        -TimeoutSec 30

    Write-Host "✅ Mock 分析成功!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📊 分析结果:" -ForegroundColor Cyan
    Write-Host "  - 交易对: BTC/USDT" -ForegroundColor White
    Write-Host "  - 当前价格: $($response.indicators.current_price)" -ForegroundColor White
    Write-Host "  - RSI: $([Math]::Round($response.indicators.rsi, 2))" -ForegroundColor White
    Write-Host "  - 报告长度: $($response.analysis_report.Length) 字符" -ForegroundColor White
    
    Write-Host ""
    Write-Host "📝 报告预览 (前 500 字符):" -ForegroundColor Yellow
    Write-Host $response.analysis_report.Substring(0, [Math]::Min(500, $response.analysis_report.Length)) -ForegroundColor Gray
    
    # Check if report contains mock indicator
    if ($response.analysis_report -match "MOCK 演示模式") {
        Write-Host ""
        Write-Host "✅ 确认使用 Mock 模式" -ForegroundColor Green
    } else {
        Write-Host ""
        Write-Host "⚠️  警告: 可能未使用 Mock 模式" -ForegroundColor Yellow
    }
    
} catch {
    Write-Host "❌ 分析失败: $_" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "错误详情: $responseBody" -ForegroundColor Red
    }
    exit 1
}

Write-Host ""
Write-Host "3️⃣  测试不同交易对 (ETH/USDT)..." -ForegroundColor Yellow
try {
    $body = @{
        symbol = "ETH/USDT"
        interval = "4h"
    } | ConvertTo-Json

    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/analyze" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body `
        -TimeoutSec 30

    Write-Host "✅ ETH/USDT 分析成功!" -ForegroundColor Green
    Write-Host "  - 当前价格: $($response.indicators.current_price)" -ForegroundColor White
    Write-Host "  - RSI: $([Math]::Round($response.indicators.rsi, 2))" -ForegroundColor White
    
} catch {
    Write-Host "❌ ETH/USDT 分析失败: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "✅ Mock 模式测试完成" -ForegroundColor Green
Write-Host ""
Write-Host "Tips:" -ForegroundColor Cyan
Write-Host "  - Visit http://localhost to view frontend" -ForegroundColor White
Write-Host "  - Mock mode does not call real AI API" -ForegroundColor White
Write-Host "  - Report content is dynamically generated based on indicators" -ForegroundColor White
