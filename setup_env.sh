#!/bin/bash

# Crypto AI Analyst - Environment Setup Script

echo "🚀 Crypto AI Analyst - 环境配置向导"
echo "======================================"
echo ""

# Check if .env already exists
if [ -f .env ]; then
    echo "⚠️  .env 文件已存在"
    read -p "是否覆盖现有配置? (y/N): " overwrite
    if [ "$overwrite" != "y" ] && [ "$overwrite" != "Y" ]; then
        echo "❌ 已取消配置"
        exit 0
    fi
fi

# Copy example file
cp .env.example .env
echo "✅ 已创建 .env 文件"
echo ""

# Configure OpenAI API Key
echo "📝 配置 OpenAI API"
echo "-------------------"
read -p "请输入 OpenAI API Key: " api_key
if [ -z "$api_key" ]; then
    echo "❌ API Key 不能为空"
    exit 1
fi

# Replace API key in .env
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    sed -i '' "s/your_openai_api_key_here/$api_key/" .env
else
    # Linux
    sed -i "s/your_openai_api_key_here/$api_key/" .env
fi

echo ""
echo "🤖 选择 API 服务类型"
echo "-------------------"
echo "1) OpenAI 官方 API (默认)"
echo "2) API 代理服务"
echo "3) Azure OpenAI"
echo "4) 本地模型服务 (Ollama/LocalAI)"
echo "5) 自定义 URL"
read -p "请选择 (1-5): " service_type

case $service_type in
    1)
        echo "✅ 使用 OpenAI 官方 API"
        ;;
    2)
        read -p "请输入代理服务 URL (例: https://api.proxy.com/v1): " proxy_url
        if [[ "$OSTYPE" == "darwin"* ]]; then
            sed -i '' "s|https://api.openai.com/v1|$proxy_url|" .env
        else
            sed -i "s|https://api.openai.com/v1|$proxy_url|" .env
        fi
        echo "✅ 已配置代理服务: $proxy_url"
        ;;
    3)
        read -p "请输入 Azure OpenAI 端点 URL: " azure_url
        if [[ "$OSTYPE" == "darwin"* ]]; then
            sed -i '' "s|https://api.openai.com/v1|$azure_url|" .env
        else
            sed -i "s|https://api.openai.com/v1|$azure_url|" .env
        fi
        echo "✅ 已配置 Azure OpenAI: $azure_url"
        ;;
    4)
        echo "选择本地服务:"
        echo "1) Ollama (http://localhost:11434/v1)"
        echo "2) LocalAI (http://localhost:8080/v1)"
        echo "3) 自定义"
        read -p "请选择 (1-3): " local_type
        case $local_type in
            1)
                local_url="http://localhost:11434/v1"
                ;;
            2)
                local_url="http://localhost:8080/v1"
                ;;
            3)
                read -p "请输入本地服务 URL: " local_url
                ;;
        esac
        if [[ "$OSTYPE" == "darwin"* ]]; then
            sed -i '' "s|https://api.openai.com/v1|$local_url|" .env
        else
            sed -i "s|https://api.openai.com/v1|$local_url|" .env
        fi
        echo "✅ 已配置本地服务: $local_url"
        ;;
    5)
        read -p "请输入自定义 URL: " custom_url
        if [[ "$OSTYPE" == "darwin"* ]]; then
            sed -i '' "s|https://api.openai.com/v1|$custom_url|" .env
        else
            sed -i "s|https://api.openai.com/v1|$custom_url|" .env
        fi
        echo "✅ 已配置自定义 URL: $custom_url"
        ;;
esac

echo ""
echo "🎯 选择模型"
echo "-------------------"
read -p "请输入模型名称 (默认: gpt-4o): " model_name
if [ ! -z "$model_name" ]; then
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sed -i '' "s/gpt-4o/$model_name/" .env
    else
        sed -i "s/gpt-4o/$model_name/" .env
    fi
    echo "✅ 已设置模型: $model_name"
else
    echo "✅ 使用默认模型: gpt-4o"
fi

echo ""
echo "✨ 配置完成！"
echo "======================================"
echo ""
echo "📋 配置摘要:"
cat .env | grep -v "^#" | grep -v "^$"
echo ""
echo "🚀 下一步:"
echo "  1. 检查配置: cat .env"
echo "  2. 启动服务: docker-compose up -d"
echo "  3. 访问应用: http://localhost"
echo ""
echo "📖 更多配置选项请查看: CONFIGURATION.md"
