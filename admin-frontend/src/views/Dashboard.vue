<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card total-card">
          <div class="stat-icon">
            <el-icon><data-board /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total || 0 }}</div>
            <div class="stat-label">总数据量</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card pending-card">
          <div class="stat-icon">
            <el-icon><clock /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.pending || 0 }}</div>
            <div class="stat-label">待标注</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card processing-card">
          <div class="stat-icon">
            <el-icon><loading /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.assigned || 0 }}</div>
            <div class="stat-label">进行中</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card completed-card">
          <div class="stat-icon">
            <el-icon><circle-check /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.annotated || 0 }}</div>
            <div class="stat-label">已完成</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>数据状态分布</span>
          </template>
          <div ref="pieChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>近7天数据量趋势</span>
          </template>
          <div ref="lineChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card class="cleaning-report-card">
          <template #header>
            <span>数据清洗报告</span>
            <span class="last-clean-time">上次清洗：{{ lastCleanTime }}</span>
          </template>
          <el-row :gutter="20">
              <el-col :span="5">
                <div class="cleaning-stats">
                  <div class="cleaning-before">
                    <div class="cleaning-value">{{ cleaningStats.before }}</div>
                    <div class="cleaning-label">清洗前</div>
                  </div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="cleaning-reduction">
                  <div class="reduction-arrow">↓</div>
                  <div class="reduction-count">去除 {{ cleaningStats.removed }} 条</div>
                  <div class="reduction-percent">占比 {{ cleaningStats.percentage }}%</div>
                </div>
              </el-col>
              <el-col :span="5">
                <div class="cleaning-stats">
                  <div class="cleaning-after">
                    <div class="cleaning-value">{{ cleaningStats.after }}</div>
                    <div class="cleaning-label">清洗后</div>
                  </div>
                </div>
              </el-col>
            <el-col :span="10">
              <div class="cleaning-rules">
                <div class="cleaning-rules-title">清洗规则</div>
                <ul class="cleaning-rules-list">
                  <li v-for="(rule, index) in cleaningRules" :key="index">
                    <el-icon><circle-check /></el-icon>
                    {{ rule }}
                  </li>
                </ul>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { DataBoard, Clock, Loading, CircleCheck } from '@element-plus/icons-vue'
import request from '@/utils/request'

const stats = ref({})
const cleaningRules = ref([
  '去重：基于标题+内容哈希值去除重复数据',
  '空值过滤：过滤标题或内容为空的数据',
  '格式校验：校验URL格式合法性',
  '敏感词过滤：过滤包含敏感词的数据'
])

const cleaningStats = computed(() => {
  const cleaned = stats.value.cleaned || 0
  const total = stats.value.total || 0
  const before = total + cleaned
  return {
    before,
    after: total,
    removed: cleaned,
    percentage: before > 0 ? ((cleaned / before) * 100).toFixed(1) : 0
  }
})

const lastCleanTime = ref('2026-07-06 14:30:00')
const pieChartRef = ref(null)
const lineChartRef = ref(null)
let pieChart = null
let lineChart = null

const fetchStats = async () => {
  try {
    stats.value = await request.get('/data/stats')
  } catch (error) {
    console.error('Failed to fetch stats:', error)
    stats.value = {
      total: 0,
      pending: 0,
      assigned: 0,
      annotated: 0,
      cleaned: 0
    }
  }
}

const initPieChart = () => {
  if (!pieChartRef.value) return

  pieChart = echarts.init(pieChartRef.value)
  pieChart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'horizontal',
      bottom: '5%',
      itemGap: 20
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '45%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderRadius: 8,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: true,
        formatter: '{b}\n{d}%'
      },
      labelLine: {
        show: true
      },
      data: [
        { value: stats.value.pending || 0, name: '待标注', itemStyle: { color: '#909399' } },
        { value: stats.value.assigned || 0, name: '进行中', itemStyle: { color: '#E6A23C' } },
        { value: stats.value.annotated || 0, name: '已完成', itemStyle: { color: '#67C23A' } },
        { value: stats.value.cleaned || 0, name: '已清洗', itemStyle: { color: '#409EFF' } }
      ]
    }]
  })
}

const initLineChart = () => {
  if (!lineChartRef.value) return

  lineChart = echarts.init(lineChartRef.value)

  const days = []
  for (let i = 6; i >= 0; i--) {
    const date = new Date()
    date.setDate(date.getDate() - i)
    days.push(`${date.getMonth() + 1}/${date.getDate()}`)
  }

  lineChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#6a7985'
        }
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: days
    },
    yAxis: {
      type: 'value',
      minInterval: 1
    },
    series: [{
      name: '新增数据',
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: {
        width: 3,
        color: '#409EFF'
      },
      itemStyle: {
        color: '#409EFF',
        borderWidth: 2,
        borderColor: '#fff'
      },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
          { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
        ])
      },
      data: [120, 200, 150, 80, 70, 110, 130]
    }]
  })
}

const handleResize = () => {
  pieChart?.resize()
  lineChart?.resize()
}

watch(stats, () => {
  initPieChart()
}, { deep: true })

onMounted(async () => {
  await fetchStats()
  setTimeout(() => {
    initPieChart()
    initLineChart()
  }, 100)
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  lineChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  margin-right: 20px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  margin: 0;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.total-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.total-card .stat-icon {
  background: rgba(255, 255, 255, 0.2);
}

.total-card .stat-icon :deep(.el-icon) {
  color: #fff;
}

.total-card .stat-value,
.total-card .stat-label {
  color: #fff;
}

.pending-card {
  background: linear-gradient(135deg, #909399 0%, #a8abb2 100%);
}

.pending-card .stat-icon {
  background: rgba(255, 255, 255, 0.2);
}

.pending-card .stat-icon :deep(.el-icon) {
  color: #fff;
}

.pending-card .stat-value,
.pending-card .stat-label {
  color: #fff;
}

.processing-card {
  background: linear-gradient(135deg, #E6A23C 0%, #f5b86e 100%);
}

.processing-card .stat-icon {
  background: rgba(255, 255, 255, 0.2);
}

.processing-card .stat-icon :deep(.el-icon) {
  color: #fff;
}

.processing-card .stat-value,
.processing-card .stat-label {
  color: #fff;
}

.completed-card {
  background: linear-gradient(135deg, #67C23A 0%, #85ce61 100%);
}

.completed-card .stat-icon {
  background: rgba(255, 255, 255, 0.2);
}

.completed-card .stat-icon :deep(.el-icon) {
  color: #fff;
}

.completed-card .stat-value,
.completed-card .stat-label {
  color: #fff;
}

.cleaning-report-card {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.cleaning-report-card :deep(.el-card__header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
}

.last-clean-time {
  font-size: 13px;
  color: #909399;
}

.cleaning-stats {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 20px 0;
}

.cleaning-reduction {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 20px 0;
}

.reduction-arrow {
  font-size: 32px;
  color: #F56C6C;
  font-weight: bold;
}

.reduction-count {
  font-size: 16px;
  font-weight: 600;
  color: #F56C6C;
  margin-top: 5px;
}

.reduction-percent {
  font-size: 13px;
  color: #909399;
}

.cleaning-before,
.cleaning-after {
  text-align: center;
  padding: 20px 30px;
  border-radius: 12px;
}

.cleaning-before {
  background: linear-gradient(135deg, #F56C6C 0%, #f78989 100%);
}

.cleaning-after {
  background: linear-gradient(135deg, #67C23A 0%, #85ce61 100%);
}

.cleaning-value {
  font-size: 32px;
  font-weight: 700;
  color: #fff;
  margin: 0;
}

.cleaning-label {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.8);
  margin-top: 5px;
}

.cleaning-rules {
  padding: 10px 0;
}

.cleaning-rules-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 15px;
}

.cleaning-rules-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.cleaning-rules-list li {
  display: flex;
  align-items: center;
  padding: 8px 0;
  font-size: 14px;
  color: #606266;
}

.cleaning-rules-list li :deep(.el-icon) {
  color: #67C23A;
  margin-right: 8px;
  font-size: 14px;
}
</style>
