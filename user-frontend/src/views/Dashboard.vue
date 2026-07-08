<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-value">{{ stats.total_tasks || 0 }}</div>
          <div class="stat-label">总任务数</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card pending-card">
          <div class="stat-value">{{ stats.pending_tasks || 0 }}</div>
          <div class="stat-label">待处理任务</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card processing-card">
          <div class="stat-value">{{ stats.processing_tasks || 0 }}</div>
          <div class="stat-label">进行中</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card completed-card">
          <div class="stat-value">{{ stats.completed_tasks || 0 }}</div>
          <div class="stat-label">已完成</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top: 20px;">
      <template #header>
        <span>最近任务</span>
      </template>
      <el-table :data="recentTasks" style="width: 100%">
        <el-table-column prop="task_name" label="任务名称" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="goToTask(row.id)">开始标注</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const stats = ref({
  total_tasks: 0,
  pending_tasks: 0,
  processing_tasks: 0,
  completed_tasks: 0
})
const recentTasks = ref([])

const fetchStats = async () => {
  try {
    console.log('开始获取统计数据...')
    const response = await request.get('/tasks', { page: 1, per_page: 1000, all: 1 })
    console.log('API响应:', response)
    const tasks = response.items || []
    console.log('任务列表:', tasks)
    
    const total = tasks.length
    const pending = tasks.filter(t => t.status === 'pending').length
    const processing = tasks.filter(t => t.status === 'assigned').length
    const completed = tasks.filter(t => t.status === 'completed' || t.status === 'annotated').length
    
    console.log('统计结果:', { total, pending, processing, completed })
    
    stats.value = {
      total_tasks: total,
      pending_tasks: pending,
      processing_tasks: processing,
      completed_tasks: completed
    }
    console.log('stats.value:', stats.value)
  } catch (error) {
    console.error('获取统计失败:', error)
    stats.value = { total_tasks: 0, pending_tasks: 0, processing_tasks: 0, completed_tasks: 0 }
  }
}

const fetchRecentTasks = async () => {
  try {
    const response = await request.get('/tasks', { page: 1, per_page: 5 })
    recentTasks.value = response.items || []
  } catch (error) {
    console.error('获取任务失败:', error)
    recentTasks.value = []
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

const goToTask = (taskId) => {
  router.push(`/annotations?task_id=${taskId}`)
}

onMounted(() => {
  fetchStats()
  fetchRecentTasks()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.stat-card {
  text-align: center;
  padding: 20px;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #409EFF;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 10px;
}

.pending-card .stat-value {
  color: #909399;
}

.processing-card .stat-value {
  color: #E6A23C;
}

.completed-card .stat-value {
  color: #67C23A;
}
</style>