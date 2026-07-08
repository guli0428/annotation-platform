<template>
  <div class="annotations-container">
    <el-card>
      <div class="toolbar">
        <el-button type="primary" @click="handleExport">导出数据</el-button>
      </div>

      <el-table :data="annotations" v-loading="loading" style="margin-top: 20px;">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="task_id" label="任务ID" />
        <el-table-column prop="data_id" label="数据ID" />
        <el-table-column prop="annotator_id" label="标注员ID" />
        <el-table-column prop="label" label="标注结果" show-overflow-tooltip />
        <el-table-column prop="quality_score" label="质量分数" />
        <el-table-column prop="submitted_at" label="提交时间" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleReview(row)">审核</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="20"
        :total="total"
        @current-change="fetchAnnotations"
        style="margin-top: 20px;"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const annotations = ref([])
const loading = ref(false)
const page = ref(1)
const total = ref(0)

const fetchAnnotations = async () => {
  loading.value = true
  try {
    const result = await request.get('/annotations', { params: { page: page.value } })
    annotations.value = result.items
    total.value = result.total
  } catch (error) {
    console.error('Failed to fetch annotations:', error)
  } finally {
    loading.value = false
  }
}

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

const handleReview = (row) => {
  ElMessage.info('审核功能开发中')
}

onMounted(() => {
  fetchAnnotations()
})
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 10px;
}
</style>
