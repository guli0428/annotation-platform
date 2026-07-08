<template>
  <div class="annotate-container">
    <el-card>
      <div class="toolbar">
        <el-select v-model="taskId" placeholder="选择任务" style="width: 200px;" @change="handleTaskChange">
          <el-option
            v-for="task in taskList"
            :key="task.id"
            :label="task.task_name"
            :value="task.id"
          />
        </el-select>
        <el-button type="primary" @click="fetchNext">下一条</el-button>
        <el-button type="success" @click="handleSubmit">提交标注</el-button>
        <el-button @click="handleSkip">跳过</el-button>
        <div class="progress-info">
          <span>已标注: {{ annotatedCount }} / {{ totalCount }}</span>
          <el-progress :percentage="progress" :stroke-width="16" style="width: 200px; margin-left: 20px;" />
        </div>
      </div>

      <div class="annotation-area" v-if="currentData">
        <el-card shadow="hover" class="data-card">
          <h3 class="data-title">{{ currentData.title }}</h3>
          <div class="data-content">{{ currentData.content }}</div>
          <div class="data-meta">
            <span class="meta-item">来源: {{ currentData.source_url }}</span>
            <span class="meta-item">ID: {{ currentData.id }}</span>
          </div>
        </el-card>

        <el-card shadow="hover" class="annotation-card">
          <h3>标注内容</h3>
          <el-form :model="annotationForm" label-width="100px">
            <el-form-item label="标注标签">
              <el-select v-model="annotationForm.labels" multiple placeholder="请选择标签" style="width: 100%;">
                <el-option label="正面" value="positive" />
                <el-option label="负面" value="negative" />
                <el-option label="中性" value="neutral" />
                <el-option label="情感分析" value="sentiment" />
                <el-option label="实体识别" value="ner" />
                <el-option label="文本分类" value="classification" />
                <el-option label="关键词提取" value="keyword" />
                <el-option label="摘要生成" value="summary" />
              </el-select>
            </el-form-item>
            <el-form-item label="标注结果">
              <el-input
                v-model="annotationForm.label"
                type="textarea"
                :rows="6"
                placeholder="请输入标注结果..."
              />
            </el-form-item>
            <el-form-item label="置信度">
              <el-slider v-model="annotationForm.confidence" :min="0" :max="100" :show-input="true" />
            </el-form-item>
            <el-form-item label="备注">
              <el-input
                v-model="annotationForm.notes"
                type="textarea"
                :rows="3"
                placeholder="如有特殊情况请备注..."
              />
            </el-form-item>
          </el-form>
        </el-card>
      </div>

      <div class="empty-state" v-else>
        <el-empty description="暂无待标注数据" />
        <el-button type="primary" @click="fetchNext" style="margin-top: 20px;">获取数据</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const taskList = ref([])
const taskId = ref(null)
const currentData = ref(null)
const annotatedCount = ref(0)
const totalCount = ref(0)

const annotationForm = reactive({
  labels: [],
  label: '',
  confidence: 80,
  notes: ''
})

const progress = computed(() => {
  if (totalCount.value === 0) return 0
  return Math.round((annotatedCount.value / totalCount.value) * 100)
})

const fetchTasks = async () => {
  try {
    const result = await request.get('/tasks/my', { params: { status: 'assigned,in_progress' } })
    taskList.value = result.items || []
    if (taskList.value.length > 0) {
      taskId.value = taskList.value[0].id
    }
  } catch (error) {
    console.error('Failed to fetch tasks:', error)
  }
}

const fetchNext = async () => {
  try {
    const params = {}
    if (taskId.value) params.task_id = taskId.value

    const result = await request.get('/data/next', { params })
    if (result) {
      currentData.value = result
      annotationForm.labels = []
      annotationForm.label = ''
      annotationForm.confidence = 80
      annotationForm.notes = ''
    } else {
      currentData.value = null
      ElMessage.info('暂无更多待标注数据')
    }
  } catch (error) {
    console.error('Failed to fetch next data:', error)
    ElMessage.error('获取数据失败')
  }
}

const handleTaskChange = () => {
  fetchNext()
}

const handleSubmit = async () => {
  if (!currentData.value) {
    ElMessage.warning('请先获取待标注数据')
    return
  }

  if (!annotationForm.label) {
    ElMessage.warning('请输入标注结果')
    return
  }

  try {
    await request.post('/annotations', {
      data_id: currentData.value.id,
      task_id: taskId.value || null,
      label: annotationForm.label,
      labels: annotationForm.labels,
      confidence: annotationForm.confidence,
      notes: annotationForm.notes
    })

    ElMessage.success('标注提交成功')
    annotatedCount.value++
    await fetchNext()
  } catch (error) {
    console.error('Failed to submit annotation:', error)
    ElMessage.error('提交失败')
  }
}

const handleSkip = async () => {
  if (!currentData.value) return

  try {
    await request.post('/annotations/skip', {
      data_id: currentData.value.id,
      task_id: taskId.value || null
    })
    ElMessage.info('已跳过')
    await fetchNext()
  } catch (error) {
    console.error('Failed to skip:', error)
    ElMessage.error('操作失败')
  }
}

onMounted(() => {
  fetchTasks()
  fetchNext()
})
</script>

<style scoped>
.annotate-container {
  width: 100%;
}

.toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 20px;
}

.progress-info {
  margin-left: auto;
  display: flex;
  align-items: center;
}

.data-card {
  margin-bottom: 20px;
}

.data-title {
  margin-top: 0;
  margin-bottom: 15px;
  color: #303133;
}

.data-content {
  line-height: 1.8;
  color: #606266;
  white-space: pre-wrap;
}

.data-meta {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
}

.meta-item {
  margin-right: 20px;
  color: #909399;
  font-size: 14px;
}

.annotation-card {
  margin-bottom: 20px;
}

.empty-state {
  text-align: center;
  padding: 50px 0;
}
</style>