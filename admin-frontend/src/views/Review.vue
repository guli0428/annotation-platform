<template>
  <div class="review">
    <el-card>
      <div class="toolbar">
        <el-select
          v-model="selectedTaskId"
          placeholder="选择要审核的任务"
          style="width: 300px;"
          @change="handleTaskChange"
          filterable
        >
          <el-option
            v-for="task in tasks"
            :key="task.id"
            :label="task.task_name"
            :value="task.id"
          />
        </el-select>
        <el-button type="primary" @click="fetchAnnotations" :disabled="!selectedTaskId">
          加载标注
        </el-button>
        <el-button type="success" @click="handleExport" :disabled="annotations.length === 0">
          导出数据
        </el-button>
      </div>

      <el-alert
        v-if="!selectedTaskId"
        title="请先选择要审核的任务"
        type="info"
        :closable="false"
        style="margin-top: 20px;"
      />

      <el-card v-if="selectedTaskId && consistencyStats" class="consistency-card" style="margin-top: 20px;">
        <template #header>
          <span>一致性统计</span>
          <el-tag v-if="consistencyStats.consistency_rate < 70" type="danger" size="small">
            ⚠️ 一致率低于70%
          </el-tag>
        </template>

        <el-alert
          v-if="!consistencyStats.has_duplicate"
          title="无重复标注，无法计算一致性"
          type="info"
          :closable="false"
          style="margin-bottom: 20px;"
        />

        <div v-else>
          <el-row :gutter="20" style="margin-bottom: 20px;">
            <el-col :span="6">
              <div class="consistency-stat">
                <div class="stat-num">{{ consistencyStats.total_items }}</div>
                <div class="stat-label">总标注数</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="consistency-stat">
                <div class="stat-num">{{ consistencyStats.consistent_items }}</div>
                <div class="stat-label">一致数</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="consistency-progress">
                <div class="progress-label">一致率</div>
                <el-progress
                  :percentage="consistencyStats.consistency_rate"
                  :color="consistencyStats.consistency_rate >= 70 ? '#67C23A' : '#F56C6C'"
                  :stroke-width="20"
                  text-inside
                />
              </div>
            </el-col>
          </el-row>

          <div class="annotator-chart">
            <div class="chart-title">标注员准确率排名</div>
            <div ref="consistencyChartRef" style="height: 300px;"></div>
          </div>

          <el-table
            v-if="consistencyStats.annotator_stats.length"
            :data="consistencyStats.annotator_stats"
            style="margin-top: 20px;"
            border
          >
            <el-table-column prop="username" label="标注员" width="150" />
            <el-table-column prop="total" label="标注数" width="100" />
            <el-table-column prop="accuracy" label="准确率" width="120">
              <template #default="{ row }">
                <el-tag :type="row.accuracy >= 70 ? 'success' : row.accuracy >= 50 ? 'warning' : 'danger'">
                  {{ row.accuracy }}%
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-card>

      <el-table
        :data="annotations"
        v-loading="loading"
        style="margin-top: 20px;"
        v-if="selectedTaskId"
      >
        <el-table-column prop="data_id" label="数据ID" width="100" />
        <el-table-column label="数据内容" width="300">
          <template #default="{ row }">
            <div class="data-content">
              {{ getDataContent(row.data_id) }}
            </div>
          </template>
        </el-table-column>
        <el-table-column label="标注结果" width="250">
          <template #default="{ row }">
            <el-tag v-if="typeof row.label === 'string'">{{ row.label }}</el-tag>
            <div v-else class="label-detail">
              <el-tag v-for="(value, key) in row.label" :key="key" style="margin: 2px;">
                {{ key }}: {{ value }}
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="标注员" width="120">
          <template #default="{ row }">
            {{ getAnnotatorName(row.annotator_id) }}
          </template>
        </el-table-column>
        <el-table-column prop="submitted_at" label="提交时间" width="180" />
        <el-table-column prop="quality_score" label="质量分数" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.quality_score" :type="getScoreTagType(row.quality_score)">
              {{ row.quality_score }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="success" @click="handleApprove(row)">
              通过
            </el-button>
            <el-button size="small" type="danger" @click="handleReject(row)">
              驳回
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-if="selectedTaskId && total > 0"
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        @current-change="fetchAnnotations"
        layout="total, prev, pager, next, jumper"
        style="margin-top: 20px;"
      />
    </el-card>

    <el-dialog title="审核标注" v-model="reviewDialogVisible" width="500px">
      <el-form :model="reviewForm" label-width="100px">
        <el-form-item label="审核结果">
          <el-radio-group v-model="reviewForm.approved">
            <el-radio :value="true">通过</el-radio>
            <el-radio :value="false">驳回</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="质量分数" v-if="reviewForm.approved">
          <el-slider
            v-model="reviewForm.quality_score"
            :min="0"
            :max="100"
            :step="5"
            show-input
          />
        </el-form-item>
        <el-form-item label="审核意见">
          <el-input
            v-model="reviewForm.comment"
            type="textarea"
            :rows="3"
            placeholder="请输入审核意见（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitReview" :loading="submitLoading">
          提交审核
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch, onUnmounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'
import request from '@/utils/request'

const tasks = ref([])
const annotations = ref([])
const dataList = ref([])
const annotators = ref([])
const loading = ref(false)
const submitLoading = ref(false)
const selectedTaskId = ref(null)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const reviewDialogVisible = ref(false)
const currentAnnotation = ref(null)
const reviewForm = reactive({
  approved: true,
  quality_score: 80,
  comment: ''
})

const consistencyStats = ref(null)
const consistencyChartRef = ref(null)
let consistencyChart = null

const fetchTasks = async () => {
  try {
    const result = await request.get('/tasks', { params: { per_page: 100 } })
    tasks.value = result.items || []
  } catch (error) {
    console.error('Failed to fetch tasks:', error)
  }
}

const fetchAnnotators = async () => {
  try {
    const result = await request.get('/auth/users')
    annotators.value = result || []
  } catch (error) {
    console.error('Failed to fetch annotators:', error)
  }
}

const fetchAnnotations = async () => {
  if (!selectedTaskId.value) return

  loading.value = true
  try {
    const result = await request.get(`/annotations/task/${selectedTaskId.value}`, {
      params: { page: page.value, per_page: pageSize.value }
    })
    annotations.value = result.items || []
    total.value = result.total || 0

    const task = tasks.value.find(t => t.id === selectedTaskId.value)
    if (task && task.data_ids) {
      await fetchDataDetails(task.data_ids)
    }
  } catch (error) {
    console.error('Failed to fetch annotations:', error)
    ElMessage.error('获取标注记录失败')
  } finally {
    loading.value = false
  }
}

const fetchDataDetails = async (dataIds) => {
  try {
    const result = await request.get('/data', { params: { per_page: 100 } })
    dataList.value = result.items?.filter(d => dataIds.includes(d.id)) || []
  } catch (error) {
    console.error('Failed to fetch data details:', error)
  }
}

const fetchConsistencyStats = async () => {
  if (!selectedTaskId.value) return

  try {
    const result = await request.get('/annotations/consistency', {
      params: { task_id: selectedTaskId.value }
    })
    consistencyStats.value = result
    await nextTick(() => {
      initConsistencyChart()
    })
  } catch (error) {
    console.error('Failed to fetch consistency stats:', error)
    consistencyStats.value = null
  }
}

const initConsistencyChart = () => {
  if (!consistencyChartRef.value || !consistencyStats.value || !consistencyStats.value.annotator_stats.length) {
    return
  }

  if (consistencyChart) {
    consistencyChart.dispose()
  }

  consistencyChart = echarts.init(consistencyChartRef.value)

  const stats = consistencyStats.value.annotator_stats
  const names = stats.map(s => s.username)
  const accuracies = stats.map(s => s.accuracy)
  const colors = stats.map(s => s.accuracy >= 70 ? '#67C23A' : s.accuracy >= 50 ? '#E6A23C' : '#F56C6C')

  consistencyChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params) => {
        const param = params[0]
        return `${param.name}<br/>准确率: <strong>${param.value}%</strong><br/>标注数: ${stats.find(s => s.username === param.name)?.total || 0}`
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
      data: names,
      axisLabel: {
        rotate: 30
      }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%'
      }
    },
    series: [{
      type: 'bar',
      data: stats.map((s, index) => ({
        value: s.accuracy,
        itemStyle: {
          color: colors[index],
          borderRadius: [4, 4, 0, 0]
        }
      })),
      barWidth: '60%'
    }]
  })
}

const handleResize = () => {
  consistencyChart?.resize()
}

const getDataContent = (dataId) => {
  const data = dataList.value.find(d => d.id === dataId)
  if (!data) return '数据未找到'
  return data.content && data.content.length > 100
    ? data.content.slice(0, 100) + '...'
    : data.content
}

const getAnnotatorName = (annotatorId) => {
  const user = annotators.value.find(u => u.id === annotatorId)
  return user ? user.username : '未知'
}

const getScoreTagType = (score) => {
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'danger'
}

const handleTaskChange = () => {
  page.value = 1
  annotations.value = []
  total.value = 0
  consistencyStats.value = null
  if (selectedTaskId.value) {
    fetchAnnotations()
    fetchConsistencyStats()
  }
}

const handleApprove = (row) => {
  currentAnnotation.value = row
  reviewForm.approved = true
  reviewForm.quality_score = 80
  reviewForm.comment = ''
  reviewDialogVisible.value = true
}

const handleReject = (row) => {
  currentAnnotation.value = row
  reviewForm.approved = false
  reviewForm.quality_score = 0
  reviewForm.comment = ''
  reviewDialogVisible.value = true
}

const submitReview = async () => {
  if (!currentAnnotation.value) return

  submitLoading.value = true
  try {
    await request.put(`/annotations/${currentAnnotation.value.id}/review`, {
      approved: reviewForm.approved,
      quality_score: reviewForm.approved ? reviewForm.quality_score : null
    })

    ElMessage.success(reviewForm.approved ? '审核通过' : '已驳回')
    reviewDialogVisible.value = false
    fetchAnnotations()
  } catch (error) {
    console.error('Failed to submit review:', error)
    ElMessage.error('审核提交失败')
  } finally {
    submitLoading.value = false
  }
}

const handleExport = async () => {
  try {
    const response = await request.get('/annotations/export', {
      params: { format: 'csv', task_ids: selectedTaskId.value },
      responseType: 'blob'
    })

    const url = window.URL.createObjectURL(new Blob([response]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `annotations_task_${selectedTaskId.value}.csv`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    ElMessage.success('导出成功')
  } catch (error) {
    console.error('Failed to export:', error)
    ElMessage.error('导出失败')
  }
}

onMounted(async () => {
  await fetchTasks()
  await fetchAnnotators()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  consistencyChart?.dispose()
})
</script>

<style scoped>
.review {
  width: 100%;
}

.toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
}

.data-content {
  max-height: 60px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.label-detail {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.consistency-card {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.consistency-card :deep(.el-card__header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.consistency-stat {
  text-align: center;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
}

.stat-num {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin: 0;
}

.stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 5px;
}

.consistency-progress {
  display: flex;
  flex-direction: column;
  justify-content: center;
  height: 100%;
}

.progress-label {
  font-size: 14px;
  color: #606266;
  margin-bottom: 10px;
  font-weight: 500;
}

.annotator-chart {
  margin-top: 20px;
}

.chart-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 15px;
}
</style>