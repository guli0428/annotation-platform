<template>
  <div class="annotations">
    <el-card>
      <template #header>
        <div class="header">
          <span>数据标注工作台</span>
          <div class="header-actions" v-if="route.query.task_id">
            <el-button size="small" @click="submitAnnotations" :loading="submitting">
              提交全部
            </el-button>
          </div>
        </div>
      </template>
      
      <!-- 未选择任务提示 -->
      <el-empty v-if="!route.query.task_id" description="请先从任务列表中选择一个任务">
        <el-button type="primary" @click="$router.push('/tasks')">前往任务列表</el-button>
      </el-empty>
      
      <!-- 进度信息 -->
      <div v-if="route.query.task_id">
        <el-row :gutter="20" style="margin-bottom: 20px;">
          <el-col :span="8">
            <el-statistic title="当前进度" :value="progress.current" />
          </el-col>
          <el-col :span="8">
            <el-statistic title="总数" :value="progress.total" />
          </el-col>
          <el-col :span="8">
            <el-statistic title="已保存" :value="savedCount" />
          </el-col>
        </el-row>
        
        <el-progress :percentage="progressPercentage" :stroke-width="20" />
      
      <!-- 当前数据项 -->
      <div v-if="currentItem" class="annotation-item">
        <el-card shadow="hover">
          <div class="item-header">
            <div class="item-info">
              <span class="item-index">第 {{ currentIndex + 1 }} / {{ batchItems.length }} 条</span>
              <h3>{{ currentItem.title }}</h3>
            </div>
            <el-tag :type="getStatusType(currentItem.status)">{{ getStatusText(currentItem.status) }}</el-tag>
          </div>
          
          <div class="item-content">
            <p><strong>内容：</strong>{{ currentItem.content }}</p>
            <p><strong>来源：</strong>{{ currentItem.source_url }}</p>
            <p><strong>时间：</strong>{{ currentItem.published_at }}</p>
          </div>
          
          <!-- 标注表单 -->
          <el-form :model="annotationForm" label-width="100px" style="margin-top: 20px;">
            <el-form-item label="分类标签">
              <el-select v-model="annotationForm.category" placeholder="请选择分类" style="width: 100%;">
                <el-option label="科技" value="tech" />
                <el-option label="娱乐" value="entertainment" />
                <el-option label="体育" value="sports" />
                <el-option label="财经" value="finance" />
                <el-option label="教育" value="education" />
                <el-option label="健康" value="health" />
                <el-option label="历史" value="history" />
                <el-option label="军事" value="military" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="质量评分">
              <el-rate v-model="annotationForm.quality" show-text :texts="['很差', '较差', '一般', '较好', '很好']" />
            </el-form-item>
            
            <el-form-item label="标注备注">
              <el-input 
                v-model="annotationForm.notes" 
                type="textarea" 
                :rows="3"
                placeholder="请输入标注备注..."
              />
            </el-form-item>
            
            <el-form-item label="是否有效">
              <el-radio-group v-model="annotationForm.is_valid">
                <el-radio :label="true">有效</el-radio>
                <el-radio :label="false">无效</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-form>
          
          <!-- 导航按钮 -->
          <div class="nav-buttons">
            <el-button 
              size="large" 
              :disabled="currentIndex === 0"
              @click="prevItem"
            >
              <el-icon><ArrowLeft /></el-icon>
              上一条
            </el-button>
            
            <el-button 
              type="primary" 
              size="large"
              @click="saveCurrent"
              :loading="saving"
            >
              <el-icon><Upload /></el-icon>
              保存
            </el-button>
            
            <el-button 
              size="large" 
              type="success"
              :disabled="currentIndex === batchItems.length - 1"
              @click="nextItem"
            >
              下一条
              <el-icon><ArrowRight /></el-icon>
            </el-button>
          </div>
        </el-card>
      </div>
      
      <!-- 批量标注列表 -->
      <div v-if="batchItems.length > 0" class="batch-items">
        <el-table :data="batchItems" style="width: 100%;">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="title" label="标题" show-overflow-tooltip />
          <el-table-column prop="category" label="分类" width="100">
            <template #default="{ row }">
              <el-tag v-if="annotations[row.id]?.category" type="success">
                {{ getCategoryText(annotations[row.id]?.category) }}
              </el-tag>
              <el-tag v-else type="info">未标注</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag v-if="savedData.has(row.id)" type="success">已保存</el-tag>
              <span v-else style="color: #909399;">未保存</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150">
            <template #default="{ row }">
              <el-button size="small" type="primary" @click="annotateItem(row)">标注</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ArrowRight, Upload } from '@element-plus/icons-vue'
import request from '@/utils/request'

const route = useRoute()
const currentItem = ref(null)
const currentIndex = ref(0)
const batchItems = ref([])
const annotations = ref({})
const savedData = ref(new Set())
const submitting = ref(false)
const saving = ref(false)

const progress = reactive({
  current: 0,
  total: 0
})

const annotationForm = reactive({
  category: '',
  quality: 3,
  notes: '',
  is_valid: true
})

const savedCount = computed(() => savedData.value.size)

const progressPercentage = computed(() => {
  if (progress.total === 0) return 0
  return Math.round((savedCount.value / progress.total) * 100)
})

const fetchBatchData = async () => {
  try {
    const taskId = route.query.task_id
    
    if (!taskId) {
      ElMessage.warning('请先从任务列表中选择一个任务')
      return
    }
    
    const response = await request.get('/tasks/batch-data', {
      task_id: taskId,
      batch_size: 10
    })
    
    batchItems.value = response.items || []
    if (batchItems.value.length > 0) {
      currentIndex.value = 0
      currentItem.value = batchItems.value[0]
      progress.total = response.total || batchItems.value.length
      loadCurrentAnnotation()
    }
  } catch (error) {
    ElMessage.error('获取数据失败')
    console.error(error)
  }
}

const loadCurrentAnnotation = () => {
  if (!currentItem.value) return
  
  const saved = annotations.value[currentItem.value.id]
  if (saved) {
    annotationForm.category = saved.category
    annotationForm.quality = saved.quality
    annotationForm.notes = saved.notes
    annotationForm.is_valid = saved.is_valid ?? true
  } else {
    annotationForm.category = ''
    annotationForm.quality = 3
    annotationForm.notes = ''
    annotationForm.is_valid = true
  }
}

const annotateItem = (item) => {
  saveAnnotation()
  const index = batchItems.value.findIndex(i => i.id === item.id)
  if (index !== -1) {
    currentIndex.value = index
    currentItem.value = item
    loadCurrentAnnotation()
  }
}

const saveAnnotation = () => {
  if (!currentItem.value) return
  
  annotations.value[currentItem.value.id] = {
    category: annotationForm.category,
    quality: annotationForm.quality,
    notes: annotationForm.notes,
    is_valid: annotationForm.is_valid
  }
}

const saveCurrent = async () => {
  if (!annotationForm.category) {
    ElMessage.warning('请先选择分类标签')
    return
  }
  
  try {
    saving.value = true
    saveAnnotation()
    
    const annotation = annotations.value[currentItem.value.id]
    await request.post('/annotations/submit', {
      task_id: route.query.task_id,
      data_id: currentItem.value.id,
      label: annotation
    })
    
    savedData.value.add(currentItem.value.id)
    ElMessage.success('标注保存成功')
  } catch (error) {
    ElMessage.error('保存失败')
    console.error(error)
  } finally {
    saving.value = false
  }
}

const prevItem = () => {
  if (currentIndex.value > 0) {
    saveAnnotation()
    currentIndex.value--
    currentItem.value = batchItems.value[currentIndex.value]
    loadCurrentAnnotation()
  }
}

const nextItem = () => {
  if (currentIndex.value < batchItems.value.length - 1) {
    saveAnnotation()
    currentIndex.value++
    currentItem.value = batchItems.value[currentIndex.value]
    loadCurrentAnnotation()
  }
}

const submitAnnotations = async () => {
  try {
    submitting.value = true
    
    const taskId = route.query.task_id
    const annotationsList = Object.entries(annotations.value).map(([dataId, annotation]) => ({
      data_id: parseInt(dataId),
      ...annotation
    }))
    
    await request.post('/annotations/batch-submit', {
      task_id: taskId,
      annotations: annotationsList
    })
    
    ElMessage.success('标注提交成功')
    annotations.value = {}
    savedData.value.clear()
    progress.current += annotationsList.length
    
    await fetchBatchData()
  } catch (error) {
    ElMessage.error('提交失败')
    console.error(error)
  } finally {
    submitting.value = false
  }
}

const getStatusType = (status) => {
  const types = {
    'pending': 'info',
    'assigned': 'warning',
    'annotated': 'success',
    'completed': 'success'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    'pending': '待处理',
    'assigned': '进行中',
    'annotated': '已标注',
    'completed': '已完成'
  }
  return texts[status] || status
}

const getCategoryText = (category) => {
  const texts = {
    'tech': '科技',
    'entertainment': '娱乐',
    'sports': '体育',
    'finance': '财经',
    'education': '教育',
    'health': '健康',
    'history': '历史',
    'military': '军事',
    'other': '其他'
  }
  return texts[category] || category
}

onMounted(() => {
  fetchBatchData()
})
</script>

<style scoped>
.annotations {
  padding: 0;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.annotation-item {
  margin-top: 20px;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.item-info {
  flex: 1;
}

.item-index {
  font-size: 12px;
  color: #909399;
  margin-right: 10px;
}

.item-header h3 {
  margin: 5px 0 0 0;
  font-size: 18px;
}

.item-content p {
  margin: 10px 0;
  line-height: 1.6;
}

.nav-buttons {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #ebf0f5;
}

.batch-items {
  margin-top: 20px;
}
</style>