<template>
  <div class="tasks-container">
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
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="task_name" label="任务名称" />
        <el-table-column prop="data_ids" label="数据数量">
          <template #default="{ row }">
            {{ row.data_ids?.length || 0 }}
          </template>
        </el-table-column>
        <el-table-column prop="annotator_id" label="标注员ID" />
        <el-table-column prop="deadline" label="截止日期" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag>{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="20"
        :total="total"
        @current-change="fetchTasks"
        style="margin-top: 20px;"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const tasks = ref([])
const loading = ref(false)
const status = ref('')
const page = ref(1)
const total = ref(0)

const fetchTasks = async () => {
  loading.value = true
  try {
    const params = { page: page.value }
    if (status.value) params.status = status.value

    const result = await request.get('/tasks', { params })
    tasks.value = result.items
    total.value = result.total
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

const handleCreate = () => {
  ElMessage.info('创建任务功能开发中')
}

const handleEdit = (row) => {
  ElMessage.info('编辑任务功能开发中')
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个任务吗？', '提示', {
      type: 'warning'
    })
    await request.delete(`/tasks/${id}`)
    ElMessage.success('删除成功')
    fetchTasks()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete:', error)
    }
  }
}

onMounted(() => {
  fetchTasks()
})
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 10px;
}
</style>
