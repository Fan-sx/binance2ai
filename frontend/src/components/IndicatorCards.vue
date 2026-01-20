<template>
  <div class="indicator-cards" v-if="indicators">
    <el-row :gutter="20">
      <!-- Current Price Card -->
      <el-col :xs="24" :sm="12" :md="8">
        <el-card class="indicator-card">
          <div class="indicator-title">当前价格</div>
          <div class="indicator-value price">
            ${{ formatNumber(indicators.current_price) }}
          </div>
        </el-card>
      </el-col>

      <!-- RSI Card -->
      <el-col :xs="24" :sm="12" :md="8">
        <el-card class="indicator-card">
          <div class="indicator-title">RSI</div>
          <div class="indicator-value" :class="getRSIClass(indicators.rsi)">
            {{ indicators.rsi ? indicators.rsi.toFixed(2) : 'N/A' }}
          </div>
          <div class="indicator-hint">
            {{ getRSIHint(indicators.rsi) }}
          </div>
        </el-card>
      </el-col>

      <!-- MACD Card -->
      <el-col :xs="24" :sm="12" :md="8">
        <el-card class="indicator-card">
          <div class="indicator-title">MACD</div>
          <div class="indicator-details">
            <div class="detail-item">
              <span class="label">DIF:</span>
              <span class="value">{{ formatIndicator(indicators.macd?.macd) }}</span>
            </div>
            <div class="detail-item">
              <span class="label">DEA:</span>
              <span class="value">{{ formatIndicator(indicators.macd?.signal) }}</span>
            </div>
            <div class="detail-item">
              <span class="label">柱状图:</span>
              <span class="value">{{ formatIndicator(indicators.macd?.histogram) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <!-- Bollinger Bands Card -->
      <el-col :xs="24" :sm="12">
        <el-card class="indicator-card">
          <div class="indicator-title">布林带</div>
          <div class="indicator-details">
            <div class="detail-item">
              <span class="label">上轨:</span>
              <span class="value">${{ formatNumber(indicators.bollinger?.upper) }}</span>
            </div>
            <div class="detail-item">
              <span class="label">中轨:</span>
              <span class="value">${{ formatNumber(indicators.bollinger?.middle) }}</span>
            </div>
            <div class="detail-item">
              <span class="label">下轨:</span>
              <span class="value">${{ formatNumber(indicators.bollinger?.lower) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- Moving Averages Card -->
      <el-col :xs="24" :sm="12">
        <el-card class="indicator-card">
          <div class="indicator-title">移动平均线</div>
          <div class="indicator-details">
            <div class="detail-item">
              <span class="label">MA7:</span>
              <span class="value">${{ formatNumber(indicators.ma?.ma7) }}</span>
            </div>
            <div class="detail-item">
              <span class="label">MA25:</span>
              <span class="value">${{ formatNumber(indicators.ma?.ma25) }}</span>
            </div>
            <div class="detail-item">
              <span class="label">MA99:</span>
              <span class="value">${{ formatNumber(indicators.ma?.ma99) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
defineProps({
  indicators: {
    type: Object,
    default: null
  }
})

const formatNumber = (value) => {
  if (value === null || value === undefined) return 'N/A'
  return value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const formatIndicator = (value) => {
  if (value === null || value === undefined) return 'N/A'
  return value.toFixed(2)
}

const getRSIClass = (rsi) => {
  if (!rsi) return ''
  if (rsi > 70) return 'rsi-overbought'
  if (rsi < 30) return 'rsi-oversold'
  return 'rsi-neutral'
}

const getRSIHint = (rsi) => {
  if (!rsi) return ''
  if (rsi > 70) return '超买'
  if (rsi < 30) return '超卖'
  return '中性'
}
</script>

<style scoped>
.indicator-cards {
  margin-bottom: 20px;
}

.indicator-card {
  text-align: center;
  min-height: 120px;
}

.indicator-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.indicator-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.indicator-value.price {
  color: #409EFF;
}

.indicator-value.rsi-overbought {
  color: #F56C6C;
}

.indicator-value.rsi-oversold {
  color: #67C23A;
}

.indicator-value.rsi-neutral {
  color: #E6A23C;
}

.indicator-hint {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.indicator-details {
  padding: 10px 0;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 20px;
  font-size: 14px;
}

.detail-item .label {
  color: #909399;
}

.detail-item .value {
  font-weight: bold;
  color: #303133;
}
</style>
