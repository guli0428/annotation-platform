<template>
  <div class="my-tasks">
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
      </div>

      <el-table :data="tasks" v-loading="loading" style="margin-top: 20px;">
        <el-table-column prop="id" label="任务ID" width="80" />
        <el-table-column prop="task_name" label="任务名称" />
        <el-table-column prop="data_ids" label="数据数量">
          <template #default="{ row }">
            {{ row.data_ids?.length || 0 }}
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
            <el-button size="small" type="primary" @click="handleStart(row)" v-if="row.status === 'assigned'">
              开始标注
            </el-button>
            <el-button size="small" type="success" @click="handleContinue(row)" v-if="row.status === 'in_progress'">
              继续标注
            </el-button>
            <el-button size="small" @click="handleDetail(row)">查看详情</el-button>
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

    <el-dialog title="任务详情" v-model="detailVisible" width="500px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="任务名">{{ currentTask?.task_name }}</el-descriptions-item>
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
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import request from '@/utils/request'

const router = useRouter()
const tasks = ref([])
const loading = ref(false)
const status = ref('')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const detailVisible = ref(false)
const currentTask = ref(null)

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

const fetchTasks = async () => {
  loading.value = true
  try {
    const params = { page: page.value, per_page: pageSize.value }
    if (status.value) params.status = status.value

    const result = await request.get('/tasks/my', { params })
    tasks.value = result.items || []
    total.value = result.total || 0
  } catch (error) {
    console.error('Failed to fetch tasks:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  page.value = 1
  fetchTasks()
}

const handleStart = async (row) => {
  try {
    await request.put(`/tasks/${row.id}/start`)
    ElMessage.success('任务已开始')
    fetchTasks()
  } catch (error) {
    console.error('Failed to start task:', error)
    ElMessage.error('启动任务失败')
  }
}

const handleContinue = (row) => {
  router.push('/annotate')
}

const handleDetail = (row) => {
  currentTask.value = row
  detailVisible.value = true
}

onMounted(() => {
  fetchTasks()
})
</script>

<style scoped>
.my-tasks {
  width: 100%;
}

.toolbar {
  display: flex;
  gap: 10px;
}
</style>