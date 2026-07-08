<template>
  <div class="quality-dashboard">
    <h2>📊 数据质量中心</h2>

    <!-- 统计卡片 -->
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-number">{{ stats.total || 0 }}</div>
            <div class="stat-label">总数据量</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-number" style="color: #67C23A">{{ stats.cleaned || 0 }}</div>
            <div class="stat-label">已清洗</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-number" style="color: #E6A23C">{{ stats.short_text || 0 }}</div>
            <div class="stat-label">短文本（需清洗）</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-number" style="color: #F56C6C">{{ stats.duplicates || 0 }}</div>
            <div class="stat-label">重复数据</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表 -->
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <div ref="pieChart" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <div ref="trendChart" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 清洗按钮 -->
    <el-card style="margin-top: 20px">
      <div style="display: flex; justify-content: space-between; align-items: center">
        <span><strong>🔄 自动清洗管道</strong></span>
        <el-button type="primary" @click="runClean" :loading="cleaning">执行清洗</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import request from '@/api/request'

const stats = ref({})
const cleaning = ref(false)
const pieChart = ref(null)
const trendChart = ref(null)

const loadStats = async () => {
  try {
    const res = await request.get('/quality/stats')
    console.log('接口返回:', res)
    stats.value = res || {}  // ← 去掉 .data
    nextTick(() => renderCharts())
  } catch (error) {
    console.error('加载失败:', error)
    ElMessage.error('加载统计数据失败')
  }
}

const renderCharts = () => {
  // 饼图：使用真实状态分布
  const pie = echarts.init(pieChart.value)
  const dist = stats.value.status_distribution || {}
  pie.setOption({
    tooltip: { trigger: 'item' },
    legend: { top: 'bottom' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: [
        { name: '待标注', value: dist.pending || 0 },
        { name: '已标注', value: dist.annotated || 0 },
        { name: '已清洗', value: dist.cleaned || 0 },
        { name: '需清洗', value: stats.value.short_text || 0 }
      ]
    }]
  })

  // 折线图：使用真实趋势数据
  const trend = echarts.init(trendChart.value)
  const daily = stats.value.daily_trend || []
  trend.setOption({
    xAxis: { type: 'category', data: daily.map(d => d.date) },
    yAxis: { type: 'value' },
    series: [{ type: 'line', data: daily.map(d => d.count), smooth: true }]
  })
}

const runClean = async () => {
  cleaning.value = true
  try {
    const res = await request.post('/quality/clean', {}, {
  timeout: 300000
})
    ElMessage.success(res.message || '清洗完成！')
    ElMessage.info(
      `清洗前: ${res.before_count} 条, ` +
      `清洗后: ${res.after_count} 条, ` +
      `删除: ${res.removed_count} 条`
    )
    loadStats()
  } catch (error) {
    ElMessage.error('清洗失败: ' + (error.message || ''))
  } finally {
    cleaning.value = false
  }
}

onMounted(loadStats)
</script>

<style scoped>
.quality-dashboard { padding: 20px; }
.stat-item { text-align: center; padding: 10px 0; }
.stat-number { font-size: 32px; font-weight: bold; }
.stat-label { color: #999; margin-top: 5px; }
</style>