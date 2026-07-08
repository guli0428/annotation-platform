<template>
  <div class="my-annotations">
    <el-card>
      <div class="toolbar">
        <el-select v-model="status" placeholder="审核状态筛选" style="width: 150px;" @change="handleSearch">
          <el-option label="全部" value="" />
          <el-option label="待审核" value="pending" />
          <el-option label="通过" value="approved" />
          <el-option label="拒绝" value="rejected" />
        </el-select>
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button type="warning" @click="handleExport">导出标注</el-button>
      </div>

      <el-table :data="annotations" v-loading="loading" style="margin-top: 20px;">
        <el-table-column prop="id" label="标注ID" width="80" />
        <el-table-column prop="data_id" label="数据ID" width="80" />
        <el-table-column prop="task_id" label="任务ID" width="80" />
        <el-table-column prop="label" label="标注结果" show-overflow-tooltip />
        <el-table-column prop="labels" label="标签">
          <template #default="{ row }">
            <el-tag v-for="tag in (row.labels || [])" :key="tag" size="small" style="margin-right: 4px;">
              {{ tag }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="confidence" label="置信度" width="100">
          <template #default="{ row }">
            {{ row.confidence }}%
          </template>
        </el-table-column>
        <el-table-column prop="review_status" label="审核状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getReviewStatusTagType(row.review_status)">
              {{ getReviewStatusText(row.review_status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="submitted_at" label="提交时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleDetail(row)">查看详情</el-button>
            <el-button size="small" type="primary" @click="handleEdit(row)" v-if="row.review_status === 'rejected'">
              重新标注
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        @current-change="fetchAnnotations"
        layout="total, prev, pager, next, jumper"
        style="margin-top: 20px;"
      />
    </el-card>

    <el-dialog title="标注详情" v-model="detailVisible" width="600px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="标注ID">{{ currentAnnotation?.id }}</el-descriptions-item>
        <el-descriptions-item label="数据ID">{{ currentAnnotation?.data_id }}</el-descriptions-item>
        <el-descriptions-item label="任务ID">{{ currentAnnotation?.task_id }}</el-descriptions-item>
        <el-descriptions-item label="置信度">{{ currentAnnotation?.confidence }}%</el-descriptions-item>
        <el-descriptions-item label="审核状态" :span="2">
          <el-tag :type="getReviewStatusTagType(currentAnnotation?.review_status)">
            {{ getReviewStatusText(currentAnnotation?.review_status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="提交时间">{{ currentAnnotation?.submitted_at }}</el-descriptions-item>
        <el-descriptions-item label="审核时间">{{ currentAnnotation?.reviewed_at || '-' }}</el-descriptions-item>
        <el-descriptions-item label="标签" :span="2">
          <el-tag v-for="tag in (currentAnnotation?.labels || [])" :key="tag" size="small" style="margin-right: 4px;">
            {{ tag }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="标注结果" :span="2">
          <div style="white-space: pre-wrap;">{{ currentAnnotation?.label }}</div>
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ currentAnnotation?.notes || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="审核意见" :span="2">
          {{ currentAnnotation?.review_comment || '-' }}
        </el-descriptions-item>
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
const annotations = ref([])
const loading = ref(false)
const status = ref('')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const detailVisible = ref(false)
const currentAnnotation = ref(null)

const getReviewStatusTagType = (status) => {
  const types = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return types[status] || 'info'
}

const getReviewStatusText = (status) => {
  const texts = {
    pending: '待审核',
    approved: '通过',
    rejected: '拒绝'
  }
  return texts[status] || status || '待审核'
}

const fetchAnnotations = async () => {
  loading.value = true
  try {
    const params = { page: page.value, per_page: pageSize.value }
    if (status.value) params.review_status = status.value

    const result = await request.get('/annotations/my', { params })
    annotations.value = result.items || []
    total.value = result.total || 0
  } catch (error) {
    console.error('Failed to fetch annotations:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  page.value = 1
  fetchAnnotations()
}

const handleDetail = (row) => {
  currentAnnotation.value = row
  detailVisible.value = true
}

const handleEdit = (row) => {
  detailVisible.value = false
  router.push('/annotate')
}

const handleExport = async () => {
  try {
    const params = {}
    if (status.value) params.review_status = status.value

    const token = localStorage.getItem('token')
    const response = await request.get('/annotations/my/export', {
      params,
      responseType: 'blob',
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'my_annotations.csv')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    ElMessage.success('导出成功')
  } catch (error) {
    console.error('Failed to export:', error)
    ElMessage.error('导出失败')
  }
}

onMounted(() => {
  fetchAnnotations()
})
</script>

<style scoped>
.my-annotations {
  width: 100%;
}

.toolbar {
  display: flex;
  gap: 10px;
}
</style>