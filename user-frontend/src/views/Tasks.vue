<template>
  <div class="tasks">
    <el-card>
      <template #header>
        <div class="header">
          <el-tabs v-model="activeTab" @tab-change="handleTabChange">
            <el-tab-pane label="可领取任务" name="available">
              <template #label>
                <el-badge :value="availableTotal" :hidden="availableTotal === 0">
                  可领取任务
                </el-badge>
              </template>
            </el-tab-pane>
            <el-tab-pane label="我的任务" name="my-tasks">
              <template #label>
                <el-badge :value="myTotal" :hidden="myTotal === 0">
                  我的任务
                </el-badge>
              </template>
            </el-tab-pane>
          </el-tabs>
          <el-button type="primary" size="small" @click="refreshTasks">
            刷新
          </el-button>
        </div>
      </template>
      
      <!-- 可领取任务列表 -->
      <div v-if="activeTab === 'available'">
        <el-table 
          :data="availableTasks" 
          style="width: 100%"
          v-loading="loading"
        >
          <el-table-column prop="id" label="任务ID" width="80" />
          <el-table-column prop="task_name" label="任务名称" />
          <el-table-column prop="data_count" label="数据量" width="100">
            <template #default="{ row }">
              {{ row.data_ids?.length || 0 }}条
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" width="180" />
          <el-table-column label="操作" width="120" fixed="right">
            <template #default="{ row }">
              <el-button 
                size="small" 
                type="primary"
                @click="claimTask(row.id)"
                :loading="claiming === row.id"
              >
                领取任务
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        
        <el-pagination
          v-model:current-page="availablePage"
          v-model:page-size="pageSize"
          :total="availableTotal"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchAvailableTasks"
          @current-change="fetchAvailableTasks"
          style="margin-top: 20px; justify-content: flex-end;"
        />
      </div>
      
      <!-- 我的任务列表 -->
      <div v-if="activeTab === 'my-tasks'">
        <el-table 
          :data="myTasks" 
          style="width: 100%"
          v-loading="loading"
        >
          <el-table-column prop="id" label="任务ID" width="80" />
          <el-table-column prop="task_name" label="任务名称" />
          <el-table-column prop="data_count" label="数据量" width="100">
            <template #default="{ row }">
              {{ row.data_ids?.length || 0 }}条
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" width="180" />
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button 
                size="small" 
                type="primary"
                @click="startAnnotation(row.id)"
                :disabled="row.status === 'completed'"
              >
                开始标注
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        
        <el-pagination
          v-model:current-page="myPage"
          v-model:page-size="pageSize"
          :total="myTotal"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchMyTasks"
          @current-change="fetchMyTasks"
          style="margin-top: 20px; justify-content: flex-end;"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const activeTab = ref('my-tasks')

// 任务数据
const availableTasks = ref([])
const myTasks = ref([])
const loading = ref(false)
const claiming = ref(null)

// 分页
const availablePage = ref(1)
const myPage = ref(1)
const pageSize = ref(20)
const availableTotal = ref(0)
const myTotal = ref(0)

// 获取可领取的任务 - 使用专门的 /tasks/available 接口
const fetchAvailableTasks = async () => {
  try {
    loading.value = true
    const response = await request.get('/tasks/available', {
      page: availablePage.value,
      per_page: pageSize.value
    })
    availableTasks.value = response.items || []
    availableTotal.value = response.total || 0
  } catch (error) {
    ElMessage.error('获取可领取任务失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 获取我的任务
const fetchMyTasks = async () => {
  try {
    loading.value = true
    const response = await request.get('/tasks', {
      page: myPage.value,
      per_page: pageSize.value
    })
    myTasks.value = response.items || []
    myTotal.value = response.total || 0
  } catch (error) {
    ElMessage.error('获取任务列表失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 领取任务
const claimTask = async (taskId) => {
  try {
    claiming.value = taskId
    await request.post(`/tasks/${taskId}/claim`)
    ElMessage.success('任务领取成功')
    await fetchAvailableTasks()
    await fetchMyTasks()
  } catch (error) {
    ElMessage.error('领取任务失败')
    console.error(error)
  } finally {
    claiming.value = null
  }
}

// 切换标签页
const handleTabChange = (tabName) => {
  if (tabName === 'available') {
    fetchAvailableTasks()
  } else {
    fetchMyTasks()
  }
}

// 刷新任务列表
const refreshTasks = () => {
  availablePage.value = 1
  myPage.value = 1
  if (activeTab.value === 'available') {
    fetchAvailableTasks()
  } else {
    fetchMyTasks()
  }
  ElMessage.success('任务列表已刷新')
}

// 开始标注
const startAnnotation = (taskId) => {
  router.push(`/annotations?task_id=${taskId}`)
}

// 获取状态类型
const getStatusType = (status) => {
  const types = {
    'pending': 'info',
    'assigned': 'warning',
    'annotated': 'success',
    'completed': 'success'
  }
  return types[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const texts = {
    'pending': '待处理',
    'assigned': '进行中',
    'annotated': '已标注',
    'completed': '已完成'
  }
  return texts[status] || status
}

onMounted(() => {
  fetchMyTasks()
})
</script>

<style scoped>
.tasks {
  padding: 0;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex: 1;
}

.header .el-tabs {
  flex: 1;
}
</style>