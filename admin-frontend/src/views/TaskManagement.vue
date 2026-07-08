<template>
  <div class="task-management">
    <el-card>
      <div class="toolbar">
        <el-select v-model="status" placeholder="状态筛选" style="width: 150px;" @change="handleSearch">
          <el-option label="全部" value="" />
          <el-option label="待分配" value="pending" />
          <el-option label="已分配" value="assigned" />
          <el-option label="进行中" value="in_progress" />
          <el-option label="已完成" value="completed" />
        </el-select>
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button type="success" @click="handleCreate">创建任务</el-button>
      </div>

      <el-table :data="tasks" v-loading="loading" style="margin-top: 20px;">
        <el-table-column prop="task_name" label="任务名" />
        <el-table-column prop="annotator_id" label="标注员" width="120">
          <template #default="{ row }">
            {{ getAnnotatorName(row.annotator_id) || '未分配' }}
          </template>
        </el-table-column>
        <el-table-column prop="deadline" label="截止日期" width="150" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleDetail(row)">查看详情</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        @current-change="fetchTasks"
        layout="total, prev, pager, next, jumper"
        style="margin-top: 20px;"
      />
    </el-card>

    <el-dialog
      :title="dialogTitle"
      v-model="dialogVisible"
      width="600px"
      :before-close="handleDialogClose"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="任务名" prop="task_name">
          <el-input v-model="form.task_name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="选择数据" prop="data_ids">
          <el-select
            v-model="form.data_ids"
            multiple
            placeholder="请选择数据"
            style="width: 100%;"
            filterable
          >
            <el-option
              v-for="item in dataList"
              :key="item.id"
              :label="item.title"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="选择标注员" prop="annotator_id">
          <el-select v-model="form.annotator_id" placeholder="请选择标注员">
            <el-option label="暂不分配" :value="null" />
            <el-option
              v-for="user in annotators"
              :key="user.id"
              :label="user.username"
              :value="user.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="截止日期" prop="deadline">
          <el-date-picker
            v-model="form.deadline"
            type="datetime"
            placeholder="请选择截止日期"
            style="width: 100%;"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleDialogClose">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
          确定
        </el-button>
      </template>
    </el-dialog>

    <el-dialog title="任务详情" v-model="detailVisible" width="500px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="任务名">{{ currentTask?.task_name }}</el-descriptions-item>
        <el-descriptions-item label="标注员">
          {{ getAnnotatorName(currentTask?.annotator_id) || '未分配' }}
        </el-descriptions-item>
        <el-descriptions-item label="数据数量">
          {{ currentTask?.data_ids?.length || 0 }}
        </el-descriptions-item>
        <el-descriptions-item label="截止日期">{{ currentTask?.deadline }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusTagType(currentTask?.status)">
            {{ getStatusText(currentTask?.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ currentTask?.created_at }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const tasks = ref([])
const loading = ref(false)
const submitLoading = ref(false)
const status = ref('')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const dataList = ref([])
const annotators = ref([])

const dialogVisible = ref(false)
const detailVisible = ref(false)
const dialogTitle = ref('创建任务')
const formRef = ref(null)
const isEdit = ref(false)
const currentTask = ref(null)

const form = reactive({
  id: null,
  task_name: '',
  data_ids: [],
  annotator_id: null,
  deadline: ''
})

const rules = {
  task_name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  data_ids: [{ required: true, message: '请选择数据', trigger: 'change' }]
}

const getStatusTagType = (status) => {
  const types = {
    pending: 'info',
    assigned: 'warning',
    in_progress: 'primary',
    completed: 'success'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待分配',
    assigned: '已分配',
    in_progress: '进行中',
    completed: '已完成'
  }
  return texts[status] || status
}

const getAnnotatorName = (id) => {
  if (!id) return null
  const user = annotators.value.find(u => u.id === id)
  return user ? user.username : null
}

const fetchTasks = async () => {
  loading.value = true
  try {
    const params = { page: page.value, per_page: pageSize.value }
    if (status.value) params.status = status.value

    const result = await request.get('/tasks', { params })
    tasks.value = result.items || []
    total.value = result.total || 0
  } catch (error) {
    console.error('Failed to fetch tasks:', error)
  } finally {
    loading.value = false
  }
}

const fetchDataList = async () => {
  try {
    const result = await request.get('/data', { params: { per_page: 100 } })
    dataList.value = result.items || []
  } catch (error) {
    console.error('Failed to fetch data:', error)
  }
}

const fetchAnnotators = async () => {
  try {
    const result = await request.get('/auth/users')
    annotators.value = result.filter(u => u.role === 'annotator') || []
  } catch (error) {
    console.error('Failed to fetch annotators:', error)
  }
}

const handleSearch = () => {
  page.value = 1
  fetchTasks()
}

const handleCreate = async () => {
  isEdit.value = false
  dialogTitle.value = '创建任务'
  Object.assign(form, { id: null, task_name: '', data_ids: [], annotator_id: null, deadline: '' })
  formRef.value?.resetFields()

  await fetchDataList()
  await fetchAnnotators()
  dialogVisible.value = true
}

const handleDetail = (row) => {
  currentTask.value = row
  detailVisible.value = true
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个任务吗？', '提示', { type: 'warning' })
    await request.delete(`/tasks/${id}`)
    ElMessage.success('删除成功')
    fetchTasks()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete:', error)
    }
  }
}

const handleSubmit = async () => {
  await formRef.value.validate().then(async () => {
    submitLoading.value = true
    try {
      const submitData = {
        task_name: form.task_name,
        data_ids: form.data_ids,
        annotator_id: form.annotator_id,
        deadline: form.deadline
      }

      if (isEdit.value) {
        await request.put(`/tasks/${form.id}`, submitData)
        ElMessage.success('更新成功')
      } else {
        await request.post('/tasks', submitData)
        ElMessage.success('创建成功')
      }
      dialogVisible.value = false
      fetchTasks()
    } catch (error) {
      console.error('Submit failed:', error)
    } finally {
      submitLoading.value = false
    }
  }).catch(err => {
    console.error('Validation failed:', err)
  })
}

const handleDialogClose = () => {
  dialogVisible.value = false
  formRef.value?.resetFields()
}

onMounted(() => {
  fetchTasks()
})
</script>

<style scoped>
.task-management {
  width: 100%;
}

.toolbar {
  display: flex;
  gap: 10px;
}
</style>
