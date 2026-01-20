<template>
  <div id="app">
    <el-container>
      <el-header class="app-header">
        <h1>Crypto AI Analyst</h1>
        <p class="subtitle">AI 驱动的加密货币合约分析助手</p>
      </el-header>
      
      <el-main class="app-main">
        <el-row :gutter="20">
          <!-- Left: Analysis Form -->
          <el-col :xs="24" :sm="24" :md="8" :lg="6">
            <AnalysisForm 
              :loading="loading" 
              @fetch-kline="handleFetchKline"
              @analyze="handleAnalyze"
              :has-kline-data="klineData !== null"
            />
          </el-col>
          
          <!-- Right: Results -->
          <el-col :xs="24" :sm="24" :md="16" :lg="18">
            <!-- Welcome Screen (shown when no data) -->
            <div v-if="!klineData && !indicators && !analysisReport" class="welcome-screen">
              <el-card class="welcome-card">
                <div class="welcome-content">
                  <div class="welcome-icon">
                    <svg viewBox="0 0 1024 1024" width="120" height="120">
                      <path d="M512 64C264.6 64 64 264.6 64 512s200.6 448 448 448 448-200.6 448-448S759.4 64 512 64z m0 820c-205.4 0-372-166.6-372-372s166.6-372 372-372 372 166.6 372 372-166.6 372-372 372z" fill="#667eea"/>
                      <path d="M512 140c-205.4 0-372 166.6-372 372s166.6 372 372 372 372-166.6 372-372-166.6-372-372-372z m0 684c-172.3 0-312-139.7-312-312s139.7-312 312-312 312 139.7 312 312-139.7 312-312 312z" fill="#764ba2"/>
                      <path d="M512 340c-94.8 0-172 77.2-172 172s77.2 172 172 172 172-77.2 172-172-77.2-172-172-172z m0 284c-61.9 0-112-50.1-112-112s50.1-112 112-112 112 50.1 112 112-50.1 112-112 112z" fill="#667eea"/>
                    </svg>
                  </div>
                  
                  <h2 class="welcome-title">欢迎使用 Crypto AI Analyst</h2>
                  <p class="welcome-description">
                    AI 驱动的专业加密货币技术分析工具
                  </p>
                  
                  <div class="welcome-features">
                    <div class="feature-item">
                      <div class="feature-icon">📊</div>
                      <h3>实时市场数据</h3>
                      <p>获取币安交易所最新 K 线数据</p>
                    </div>
                    
                    <div class="feature-item">
                      <div class="feature-icon">📈</div>
                      <h3>技术指标分析</h3>
                      <p>RSI、MACD、布林带等专业指标</p>
                    </div>
                    
                    <div class="feature-item">
                      <div class="feature-icon">🤖</div>
                      <h3>AI 智能分析</h3>
                      <p>基于技术指标的专业交易建议</p>
                    </div>
                  </div>
                  
                  <div class="welcome-steps">
                    <h3 class="steps-title">开始使用</h3>
                    <div class="steps-list">
                      <div class="step-item">
                        <span class="step-number">1</span>
                        <span class="step-text">选择交易对和时间周期</span>
                      </div>
                      <div class="step-item">
                        <span class="step-number">2</span>
                        <span class="step-text">点击"查看 K 线图"按钮</span>
                      </div>
                      <div class="step-item">
                        <span class="step-number">3</span>
                        <span class="step-text">点击"AI 智能分析"获取建议</span>
                      </div>
                    </div>
                  </div>
                  
                  <div class="welcome-footer">
                    <el-tag type="info" size="small">💡 提示：当前使用 Mock 演示模式</el-tag>
                  </div>
                </div>
              </el-card>
            </div>
            
            <!-- Results Container (shown when has data) -->
            <div v-else class="results-container">
              <!-- K Line Chart -->
              <KLineChart 
                :kline-data="klineData"
                :symbol="currentSymbol"
                :interval="currentInterval"
              />
              
              <!-- Indicators -->
              <IndicatorCards 
                v-if="indicators"
                :indicators="indicators" 
              />
              
              <!-- Analysis Report -->
              <AnalysisReport :report="analysisReport" />
            </div>
          </el-col>
        </el-row>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import AnalysisForm from './components/AnalysisForm.vue'
import IndicatorCards from './components/IndicatorCards.vue'
import AnalysisReport from './components/AnalysisReport.vue'
import KLineChart from './components/KLineChart.vue'

const loading = ref(false)
const analysisReport = ref('')
const indicators = ref(null)
const klineData = ref(null)
const currentSymbol = ref('')
const currentInterval = ref('')

// API base URL - adjust based on environment
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const handleFetchKline = async (params) => {
  loading.value = true
  klineData.value = null
  analysisReport.value = ''
  indicators.value = null
  currentSymbol.value = params.symbol
  currentInterval.value = params.interval
  
  try {
    // 通过后端 API 获取 K 线数据
    const response = await axios.post(`${API_BASE_URL}/api/kline`, {
      symbol: params.symbol,
      interval: params.interval,
      limit: 100
    })
    
    // 使用后端返回的数据
    klineData.value = response.data.data
    
    ElMessage.success('K 线数据加载成功！')
  } catch (error) {
    console.error('Fetch K-line error:', error)
    
    let errorMessage = '获取 K 线数据失败，请稍后重试'
    
    if (error.response) {
      if (error.response.data && error.response.data.detail) {
        errorMessage = error.response.data.detail
      } else if (error.response.status === 400) {
        errorMessage = '请求参数错误或无法获取市场数据'
      } else if (error.response.status === 500) {
        errorMessage = '服务器内部错误，请稍后重试'
      }
    } else if (error.request) {
      errorMessage = '无法连接到服务器，请检查网络连接'
    }
    
    ElMessage.error(errorMessage)
  } finally {
    loading.value = false
  }
}

const handleAnalyze = async (params) => {
  loading.value = true
  analysisReport.value = ''
  indicators.value = null
  
  try {
    const response = await axios.post(`${API_BASE_URL}/api/analyze`, {
      symbol: params.symbol,
      interval: params.interval
    })
    
    // Success
    analysisReport.value = response.data.analysis_report
    indicators.value = response.data.indicators
    
    ElMessage.success('分析完成！')
  } catch (error) {
    // Error handling
    console.error('Analysis error:', error)
    
    let errorMessage = '分析失败，请稍后重试'
    
    if (error.response) {
      // Server responded with error
      if (error.response.data && error.response.data.detail) {
        errorMessage = error.response.data.detail
      } else if (error.response.status === 400) {
        errorMessage = '请求参数错误或无法获取市场数据'
      } else if (error.response.status === 500) {
        errorMessage = '服务器内部错误，请稍后重试'
      }
    } else if (error.request) {
      // Request made but no response
      errorMessage = '无法连接到服务器，请检查网络连接'
    }
    
    ElMessage.error(errorMessage)
  } finally {
    loading.value = false
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 
               'Microsoft YaHei', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.app-header {
  background: rgba(255, 255, 255, 0.95);
  text-align: center;
  padding: 30px 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.app-header h1 {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 8px;
}

.app-header .subtitle {
  font-size: 14px;
  color: #909399;
}

.app-main {
  padding: 30px 20px;
  max-width: 1400px;
  margin: 0 auto;
  min-height: calc(100vh - 140px);
}

.results-container {
  min-height: 600px;
}

/* Welcome Screen Styles */
.welcome-screen {
  min-height: 600px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.welcome-card {
  max-width: 800px;
  width: 100%;
  background: rgba(255, 255, 255, 0.98);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
}

.welcome-content {
  text-align: center;
  padding: 40px 20px;
}

.welcome-icon {
  margin-bottom: 30px;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-10px);
  }
}

.welcome-title {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.welcome-description {
  font-size: 16px;
  color: #606266;
  margin-bottom: 40px;
  line-height: 1.6;
}

.welcome-features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 24px;
  margin-bottom: 40px;
  padding: 0 20px;
}

.feature-item {
  padding: 24px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
  border-radius: 12px;
  transition: all 0.3s ease;
}

.feature-item:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 16px rgba(102, 126, 234, 0.2);
}

.feature-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.feature-item h3 {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.feature-item p {
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
}

.welcome-steps {
  background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
  border-radius: 12px;
  padding: 32px;
  margin-bottom: 32px;
}

.steps-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 24px;
}

.steps-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 500px;
  margin: 0 auto;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.step-item:hover {
  transform: translateX(8px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
}

.step-number {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 50%;
  font-weight: bold;
  font-size: 16px;
  flex-shrink: 0;
}

.step-text {
  font-size: 15px;
  color: #303133;
  text-align: left;
}

.welcome-footer {
  padding-top: 24px;
  border-top: 1px solid #EBEEF5;
}

@media (max-width: 768px) {
  .app-header h1 {
    font-size: 24px;
  }
  
  .app-main {
    padding: 20px 10px;
  }
  
  .results-container {
    min-height: 400px;
  }
  
  .welcome-screen {
    min-height: 400px;
  }
  
  .welcome-content {
    padding: 24px 16px;
  }
  
  .welcome-title {
    font-size: 24px;
  }
  
  .welcome-description {
    font-size: 14px;
  }
  
  .welcome-features {
    grid-template-columns: 1fr;
    gap: 16px;
    padding: 0;
  }
  
  .feature-item {
    padding: 20px;
  }
  
  .feature-icon {
    font-size: 36px;
  }
  
  .welcome-steps {
    padding: 24px 16px;
  }
  
  .steps-title {
    font-size: 18px;
  }
  
  .step-item {
    padding: 12px;
  }
  
  .step-number {
    width: 32px;
    height: 32px;
    font-size: 14px;
  }
  
  .step-text {
    font-size: 14px;
  }
}
</style>
