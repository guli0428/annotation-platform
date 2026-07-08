<template>
  <div class="logs-management">
    <el-card>
      <div class="toolbar">
        <el-select v-model="filters.user_id" placeholder="选择用户" style="width: 150px;">
          <el-option label="全部" :value="null" />
          <el-option v-for="user in userList" :key="user.id" :label="user.username" :value="user.id" />
        </el-select>
        <el-select v-model="filters.action" placeholder="选择操作类型" style="width: 150px;">
          <el-option label="全部" :value="''" />
          <el-option v-for="action in actionList" :key="action" :label="action" :value="action" />
        </el-select>
        <el-date-picker
          v-model="filters.dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          style="width: 300px;"
        />
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button type="success" @click="handleExport">
          <el-icon><download /></el-icon>
          导出日志
        </el-button>
      </div>

      <el-table
        :data="logsList"
        v-loading="loading"
        style="margin-top: 20px;"
        border
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="操作人" width="120" />
        <el-table-column prop="action" label="操作类型" width="150">
          <template #default="{ row }">
            <el-tag :type="getActionTagType(row.action)">
              {{ row.action }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="details" label="详情" min-width="300">
          <template #default="{ row }">
            <span class="details-text">{{ row.details || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="timestamp" label="操作时间" width="200">
          <template #default="{ row }">
            {{ formatDateTime(row.timestamp) }}
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        @current-change="fetchLogs"
        layout="total, prev, pager, next, jumper"
        style="margin-top: 20px;"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import request from '@/utils/request'
import axios from 'axios'

const logsList = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const userList = ref([])
const actionList = ref([])

const filters = reactive({
  user_id: null,
  action: '',
  dateRange: null
})

const getActionTagType = (action) => {
  if (action.includes('登录') || action.includes('注册')) {
    return 'primary'
  } else if (action.includes('新增') || action.includes('创建') || action.includes('领取')) {
    return 'success'
  } else if (action.includes('编辑') || action.includes('更新')) {
    return 'warning'
  } else if (action.includes('删除')) {
    return 'danger'
  } else if (action.includes('审核')) {
    return action.includes('通过') ? 'success' : 'danger'
  } else if (action.includes('导入') || action.includes('导出')) {
    return 'info'
  }
  return 'info'
}

const formatDateTime = (timestamp) => {
  if (!timestamp) return '-'
  const date = new Date(timestamp)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

const fetchUsers = async () => {
  try {
    const result = await request.get('/auth/users')
    userList.value = result || []
  } catch (error) {
    console.error('Failed to fetch users:', error)
  }
}

const fetchActions = async () => {
  try {
    const result = await request.get('/logs/actions')
    actionList.value = result || []
  } catch (error) {
    console.error('Failed to fetch actions:', error)
  }
}

const fetchLogs = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      per_page: pageSize.value
    }

    if (filters.user_id !== null && filters.user_id !== undefined) {
      params.user_id = filters.user_id
    }

    if (filters.action) {
      params.action = filters.action
    }

    if (filters.dateRange && filters.dateRange.length === 2) {
      params.start_time = filters.dateRange[0].toISOString()
      params.end_time = filters.dateRange[1].toISOString()
    }

    const result = await request.get('/logs', { params })
    logsList.value = result.items || []
    total.value = result.total || 0
  } catch (error) {
    console.error('Failed to fetch logs:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  page.value = 1
  fetchLogs()
}

const handleExport = async () => {
  try {
    const params = {}
    
    if (filters.user_id !== null && filters.user_id !== undefined) {
      params.user_id = filters.user_id
    }

    if (filters.action) {
      params.action = filters.action
    }

    if (filters.dateRange && filters.dateRange.length === 2) {
      params.start_time = filters.dateRange[0].toISOString()
      params.end_time = filters.dateRange[1].toISOString()
    }

    const token = localStorage.getItem('token')
    const response = await axios.get('/api/logs', {
      params,
      responseType: 'blob',
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    const logs = JSON.parse(response.data)
    let csvContent = '\uFEFF操作人,操作类型,详情,操作时间\n'
    
    logs.items.forEach(log => {
      const username = log.username || '匿名'
      const details = (log.details || '').replace(/,/g, '，').replace(/\n/g, ' ')
      const timestamp = formatDateTime(log.timestamp)
      csvContent += `${username},${log.action},${details},${timestamp}\n`
    })

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'logs_export.csv')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败，请重试')
    console.error('Export error:', error)
  }
}

onMounted(() => {
  fetchUsers()
  fetchActions()
  fetchLogs()
})
</script>

<style scoped>
.logs-management {
  width: 100%;
}

.toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}

.details-text {
  word-break: break-all;
}
</style>
