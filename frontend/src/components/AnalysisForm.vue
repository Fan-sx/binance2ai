<template>
  <el-card class="analysis-form-card">
    <template #header>
      <div class="card-header">
        <span>分析参数</span>
      </div>
    </template>
    
    <el-form :model="form" label-position="top">
      <el-form-item label="交易对">
        <el-select 
          v-model="form.symbol" 
          placeholder="请选择交易对"
          :disabled="loading"
          style="width: 100%"
        >
          <el-option
            v-for="symbol in symbolOptions"
            :key="symbol"
            :label="symbol"
            :value="symbol"
          />
        </el-select>
      </el-form-item>
      
      <el-form-item label="时间周期">
        <el-select 
          v-model="form.interval" 
          placeholder="请选择时间周期"
          :disabled="loading"
          style="width: 100%"
        >
          <el-option
            v-for="interval in intervalOptions"
            :key="interval"
            :label="interval"
            :value="interval"
          />
        </el-select>
      </el-form-item>
      
      <el-form-item>
        <el-button 
          type="primary" 
          @click="handleFetchKline"
          :loading="loading"
          :disabled="loading"
          style="width: 100%; margin-bottom: 10px"
        >
          {{ loading ? '加载中...' : '查看 K 线图' }}
        </el-button>
        
        <el-button 
          type="success" 
          @click="handleAnalyze"
          :loading="loading"
          :disabled="loading || !hasKlineData"
          style="width: 100%"
        >
          {{ loading ? '分析中...' : 'AI 智能分析' }}
        </el-button>
        
        <div v-if="!hasKlineData" class="hint-text">
          请先查看 K 线图后再进行分析
        </div>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup>
import { reactive } from 'vue'

const props = defineProps({
  loading: {
    type: Boolean,
    default: false
  },
  hasKlineData: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['fetch-kline', 'analyze'])

const form = reactive({
  symbol: 'BTC/USDT',
  interval: '1h'
})

// 主流币种选项
const symbolOptions = [
  'BTC/USDT',   // 比特币
  'ETH/USDT',   // 以太坊
  'BNB/USDT',   // 币安币
  'SOL/USDT',   // Solana
  'XRP/USDT',   // 瑞波币
  'ADA/USDT',   // 艾达币
  'DOGE/USDT',  // 狗狗币
  'AVAX/USDT',  // 雪崩
  'DOT/USDT',   // 波卡
  'MATIC/USDT', // Polygon
  'LINK/USDT',  // Chainlink
  'UNI/USDT',   // Uniswap
  'ATOM/USDT',  // Cosmos
  'LTC/USDT',   // 莱特币
  'ETC/USDT',   // 以太经典
]

// 时间周期选项
const intervalOptions = [
  '1m',   // 1分钟
  '5m',   // 5分钟
  '15m',  // 15分钟
  '30m',  // 30分钟
  '1h',   // 1小时
  '2h',   // 2小时
  '4h',   // 4小时
  '6h',   // 6小时
  '12h',  // 12小时
  '1d',   // 1天
  '3d',   // 3天
  '1w',   // 1周
]

const handleFetchKline = () => {
  emit('fetch-kline', { ...form })
}

const handleAnalyze = () => {
  emit('analyze', { ...form })
}
</script>

<style scoped>
.analysis-form-card {
  height: 100%;
}

.card-header {
  font-weight: bold;
  font-size: 16px;
}

.hint-text {
  margin-top: 10px;
  font-size: 12px;
  color: #909399;
  text-align: center;
}
</style>
