<template>
  <div class="annotate-container">
    <n-card :title="`标注任务: ${task?.task_name || ''}`">
      <n-grid :cols="24" :x-gap="16">
        <n-grid-item :span="10">
          <n-card title="待标注内容" class="data-card">
            <n-space vertical size="large">
              <n-alert type="info" :show-icon="false">
                <n-space vertical>
                  <div><strong>数据ID:</strong> {{ currentData?.id }}</div>
                  <div><strong>标题:</strong> {{ currentData?.title }}</div>
                </n-space>
              </n-alert>

              <div class="content-section">
                <h4>内容:</h4>
                <n-scrollbar style="max-height: 400px;">
                  <div class="content-text" v-if="currentData">
                    {{ currentData.content }}
                  </div>
                  <n-empty v-else description="没有更多数据" />
                </n-scrollbar>
              </div>

              <n-progress
                type="line"
                :percentage="progressPercentage"
                :show-indicator="true"
                :height="20"
                status="success"
              >
                <span>进度: {{ submittedCount }} / {{ totalCount }}</span>
              </n-progress>
            </n-space>
          </n-card>
        </n-grid-item>

        <n-grid-item :span="14">
          <n-card title="标注表单" class="form-card">
            <n-form
              :model="annotationForm"
              ref="formRef"
              label-placement="top"
              v-if="currentData"
            >
              <n-form-item label="情感标签" path="sentiment">
                <n-radio-group
                  v-model:value="annotationForm.sentiment"
                  name="sentiment"
                >
                  <n-radio-button
                    v-for="(item, index) in sentimentOptions"
                    :key="item.value"
                    :value="item.value"
                  >
                    {{ item.label }} ({{ index + 1 }})
                  </n-radio-button>
                </n-radio-group>
              </n-form-item>

              <n-form-item label="类别标签" path="categories">
                <n-checkbox-group v-model:value="annotationForm.categories">
                  <n-space>
                    <n-checkbox
                      v-for="(item, index) in categoryOptions"
                      :key="item.value"
                      :value="item.value"
                      :label="item.label"
                      :disabled="annotationForm.categories.length >= 3 && !annotationForm.categories.includes(item.value)"
                    >
                      {{ item.label }} ({{ index + 1 }})
                    </n-checkbox>
                  </n-space>
                </n-checkbox-group>
              </n-form-item>

              <n-form-item label="关键词" path="keywords">
                <n-dynamic-tags v-model:tags="annotationForm.keywords" />
              </n-form-item>

              <n-form-item label="标注备注" path="notes">
                <n-input
                  v-model:value="annotationForm.notes"
                  type="textarea"
                  placeholder="请输入备注信息..."
                  :rows="3"
                />
              </n-form-item>

              <n-form-item>
                <n-space>
                  <n-button
                    type="primary"
                    size="large"
                    @click="handleSubmit"
                    :loading="submitLoading"
                    :disabled="!isFormValid"
                  >
                    提交标注 (Enter)
                  </n-button>
                  <n-button
                    size="large"
                    @click="handleSkip"
                  >
                    跳过 (S)
                  </n-button>
                  <n-button
                    size="large"
                    @click="handlePrev"
                    :disabled="currentIndex <= 0"
                  >
                    上一条 (←)
                  </n-button>
                </n-space>
              </n-form-item>
            </n-form>

            <n-empty v-else description="标注已完成" />
          </n-card>
        </n-grid-item>
      </n-grid>

      <div class="shortcut-hints">
        <n-space>
          <n-tag>快捷键:</n-tag>
          <n-tag type="info">1-9 选择标签</n-tag>
          <n-tag type="info">Enter 提交</n-tag>
          <n-tag type="info">S 跳过</n-tag>
          <n-tag type="info">← → 切换</n-tag>
        </n-space>
      </div>
    </n-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import request from '@/api/request'

const route = useRoute()
const router = useRouter()
const message = useMessage()
const formRef = ref(null)
const submitLoading = ref(false)

const task = ref(null)
const dataList = ref([])
const currentIndex = ref(0)
const submittedDataIds = ref(new Set())

const sentimentOptions = [
  { value: 'positive', label: '积极' },
  { value: 'negative', label: '消极' },
  { value: 'neutral', label: '中性' }
]

const categoryOptions = [
  { value: 'news', label: '新闻' },
  { value: 'product', label: '产品' },
  { value: 'service', label: '服务' },
  { value: 'price', label: '价格' },
  { value: 'quality', label: '质量' },
  { value: 'experience', label: '体验' }
]

const annotationForm = reactive({
  sentiment: null,
  categories: [],
  keywords: [],
  notes: ''
})

const currentData = computed(() => {
  if (currentIndex.value < dataList.value.length) {
    return dataList.value[currentIndex.value]
  }
  return null
})

const totalCount = computed(() => dataList.value.length)
const submittedCount = computed(() => submittedDataIds.value.size)
const remainingCount = computed(() => totalCount.value - submittedCount.value)
const progressPercentage = computed(() => {
  if (totalCount.value === 0) return 0
  return Math.round((submittedCount.value / totalCount.value) * 100)
})

const isFormValid = computed(() => {
  return annotationForm.sentiment !== null && annotationForm.categories.length > 0
})

const taskId = computed(() => route.params.taskId)

const fetchTask = async () => {
  try {
    const result = await request.get(`/tasks/${taskId.value}`)
    task.value = result
    if (result.data_ids && result.data_ids.length > 0) {
      await fetchDataDetails(result.data_ids)
    }
  } catch (error) {
    console.error('Failed to fetch task:', error)
    message.error('获取任务信息失败')
    router.push('/tasks')
  }
}

const fetchDataDetails = async (dataIds) => {
  try {
    const result = await request.get('/data', { params: { per_page: 100 } })
    dataList.value = result.items?.filter(d => dataIds.includes(d.id)) || []
    resetForm()
  } catch (error) {
    console.error('Failed to fetch data:', error)
    message.error('获取数据失败')
  }
}

const resetForm = () => {
  annotationForm.sentiment = null
  annotationForm.categories = []
  annotationForm.keywords = []
  annotationForm.notes = ''
}

const buildAnnotationLabel = () => {
  return {
    sentiment: annotationForm.sentiment,
    categories: annotationForm.categories,
    keywords: annotationForm.keywords,
    notes: annotationForm.notes
  }
}

const handleSubmit = async () => {
  if (!isFormValid.value || !currentData.value) {
    message.warning('请完善标注信息')
    return
  }

  submitLoading.value = true
  try {
    await request.post('/annotations', {
      task_id: parseInt(taskId.value),
      data_id: currentData.value.id,
      label: buildAnnotationLabel()
    })

    message.success('标注提交成功')
    submittedDataIds.value.add(currentData.value.id)

    if (currentIndex.value < dataList.value.length - 1) {
      currentIndex.value++
      resetForm()
    } else {
      message.success('所有数据已标注完成')
      router.push('/tasks')
    }
  } catch (error) {
    console.error('Failed to submit annotation:', error)
    message.error('标注提交失败')
  } finally {
    submitLoading.value = false
  }
}

const handleSkip = () => {
  if (currentIndex.value < dataList.value.length - 1) {
    currentIndex.value++
    resetForm()
    message.info('已跳过当前数据')
  } else {
    message.info('已是最后一条数据')
  }
}

const handlePrev = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
    resetForm()
  }
}

const handleKeyDown = (event) => {
  if (event.target.tagName === 'INPUT' || event.target.tagName === 'TEXTAREA') {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      handleSubmit()
    }
    return
  }

  if (event.key === 'Enter') {
    handleSubmit()
  } else if (event.key === 's' || event.key === 'S') {
    handleSkip()
  } else if (event.key === 'ArrowLeft') {
    handlePrev()
  } else if (event.key === 'ArrowRight') {
    if (currentIndex.value < dataList.value.length - 1) {
      handleSkip()
    }
  } else if (event.key >= '1' && event.key <= '9') {
    const index = parseInt(event.key) - 1
    if (index < sentimentOptions.length) {
      annotationForm.sentiment = sentimentOptions[index].value
    } else {
      const catIndex = index - sentimentOptions.length
      if (catIndex < categoryOptions.length) {
        const catValue = categoryOptions[catIndex].value
        if (annotationForm.categories.includes(catValue)) {
          annotationForm.categories = annotationForm.categories.filter(c => c !== catValue)
        } else if (annotationForm.categories.length < 3) {
          annotationForm.categories.push(catValue)
        }
      }
    }
  }
}

onMounted(() => {
  fetchTask()
  window.addEventListener('keydown', handleKeyDown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
})
</script>

<style scoped>
.annotate-container {
  width: 100%;
}

.data-card {
  height: 100%;
}

.form-card {
  height: 100%;
}

.content-section {
  margin-top: 16px;
}

.content-section h4 {
  margin-bottom: 8px;
  color: #666;
}

.content-text {
  padding: 12px;
  background-color: #f5f7f9;
  border-radius: 4px;
  line-height: 1.8;
  white-space: pre-wrap;
  word-break: break-word;
}

.shortcut-hints {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: center;
}
</style>