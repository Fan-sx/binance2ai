<template>
  <el-card class="kline-chart-card">
    <template #header>
      <div class="card-header">
        <span>K 线图</span>
        <span class="symbol-info" v-if="symbol && interval">{{ symbol }} - {{ interval }}</span>
        <el-tag v-if="klineData && klineData.length > 0" type="success" size="small">
          {{ klineData.length }} 条数据
        </el-tag>
      </div>
    </template>
    
    <div v-if="klineData && klineData.length > 0">
      <v-chart 
        class="chart" 
        :option="chartOption" 
        autoresize
      />
    </div>
    
    <el-empty 
      v-else
      description="暂无 K 线数据"
      :image-size="120"
    >
      <template #description>
        <p class="empty-description">
          请选择交易对和时间周期，然后点击 "查看 K 线图" 按钮
        </p>
      </template>
    </el-empty>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { CandlestickChart, LineChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  DataZoomComponent,
  LegendComponent
} from 'echarts/components'

use([
  CanvasRenderer,
  CandlestickChart,
  LineChart,
  TitleComponent,
  TooltipComponent,
  GridComponent,
  DataZoomComponent,
  LegendComponent
])

const props = defineProps({
  klineData: {
    type: Array,
    default: () => []
  },
  symbol: {
    type: String,
    default: ''
  },
  interval: {
    type: String,
    default: ''
  }
})

const chartOption = computed(() => {
  if (!props.klineData || props.klineData.length === 0) {
    return {}
  }

  // 处理 K 线数据
  const dates = props.klineData.map(item => {
    const date = new Date(item.timestamp)
    return `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`
  })
  
  const values = props.klineData.map(item => [
    item.open,
    item.close,
    item.low,
    item.high
  ])

  const volumes = props.klineData.map(item => item.volume)

  return {
    animation: true,
    legend: {
      bottom: 10,
      left: 'center',
      data: ['K线', '成交量']
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      },
      borderWidth: 1,
      borderColor: '#ccc',
      padding: 10,
      textStyle: {
        color: '#000'
      },
      formatter: function (params) {
        const data = params[0]
        const kline = values[data.dataIndex]
        return `
          <div style="font-size: 14px;">
            <div><strong>${dates[data.dataIndex]}</strong></div>
            <div>开盘: ${kline[0].toFixed(2)}</div>
            <div>收盘: ${kline[1].toFixed(2)}</div>
            <div>最低: ${kline[2].toFixed(2)}</div>
            <div>最高: ${kline[3].toFixed(2)}</div>
            <div>成交量: ${volumes[data.dataIndex].toFixed(2)}</div>
          </div>
        `
      }
    },
    axisPointer: {
      link: [{ xAxisIndex: 'all' }],
      label: {
        backgroundColor: '#777'
      }
    },
    grid: [
      {
        left: '10%',
        right: '8%',
        height: '50%'
      },
      {
        left: '10%',
        right: '8%',
        top: '70%',
        height: '15%'
      }
    ],
    xAxis: [
      {
        type: 'category',
        data: dates,
        boundaryGap: false,
        axisLine: { onZero: false },
        splitLine: { show: false },
        min: 'dataMin',
        max: 'dataMax',
        axisPointer: {
          z: 100
        }
      },
      {
        type: 'category',
        gridIndex: 1,
        data: dates,
        boundaryGap: false,
        axisLine: { onZero: false },
        axisTick: { show: false },
        splitLine: { show: false },
        axisLabel: { show: false },
        min: 'dataMin',
        max: 'dataMax'
      }
    ],
    yAxis: [
      {
        scale: true,
        splitArea: {
          show: true
        }
      },
      {
        scale: true,
        gridIndex: 1,
        splitNumber: 2,
        axisLabel: { show: false },
        axisLine: { show: false },
        axisTick: { show: false },
        splitLine: { show: false }
      }
    ],
    dataZoom: [
      {
        type: 'inside',
        xAxisIndex: [0, 1],
        start: 70,
        end: 100
      },
      {
        show: true,
        xAxisIndex: [0, 1],
        type: 'slider',
        bottom: 60,
        start: 70,
        end: 100
      }
    ],
    series: [
      {
        name: 'K线',
        type: 'candlestick',
        data: values,
        itemStyle: {
          color: '#ef5350',
          color0: '#26a69a',
          borderColor: '#ef5350',
          borderColor0: '#26a69a'
        }
      },
      {
        name: '成交量',
        type: 'bar',
        xAxisIndex: 1,
        yAxisIndex: 1,
        data: volumes,
        itemStyle: {
          color: function(params) {
            const kline = values[params.dataIndex]
            return kline[1] > kline[0] ? '#ef5350' : '#26a69a'
          }
        }
      }
    ]
  }
})
</script>

<style scoped>
.kline-chart-card {
  margin-bottom: 20px;
  min-height: 400px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
  font-size: 16px;
  gap: 10px;
}

.symbol-info {
  font-size: 14px;
  color: #909399;
  font-weight: normal;
  flex: 1;
  text-align: center;
}

.empty-description {
  color: #909399;
  font-size: 14px;
  line-height: 1.6;
  max-width: 400px;
  margin: 10px auto;
}

.chart {
  height: 500px;
  width: 100%;
}
</style>
