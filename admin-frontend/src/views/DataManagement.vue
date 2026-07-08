<template>
  <div class="data-management">
    <el-card>
      <div class="toolbar">
        <el-input
          v-model="keyword"
          placeholder="按标题搜索"
          style="width: 250px;"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button type="success" @click="handleAdd">新增</el-button>
        <el-button type="danger" @click="handleBatchDelete" :disabled="selectedIds.length === 0">
          批量删除
        </el-button>
        <el-button type="warning" @click="importDialogVisible = true">
          <el-icon><upload /></el-icon>
          📤 导入
        </el-button>
        <el-button type="primary" @click="handleExport">
          <el-icon><download /></el-icon>
          📥 导出CSV
        </el-button>
      </div>

      <el-table
        :data="dataList"
        v-loading="loading"
        style="margin-top: 20px;"
        :row-key="(row) => row.id"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="content" label="内容" width="400">
          <template #default="{ row }">
            {{ row.content && row.content.length > 100 ? row.content.slice(0, 100) + '...' : row.content }}
          </template>
        </el-table-column>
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
            <el-button size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        @current-change="fetchData"
        layout="total, prev, pager, next, jumper"
        style="margin-top: 20px;"
      />
    </el-card>

    <el-dialog
      :title="dialogTitle"
      v-model="dialogVisible"
      width="500px"
      :before-close="handleDialogClose"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="form.content"
            type="textarea"
            :rows="4"
            placeholder="请输入内容"
          />
        </el-form-item>
        <el-form-item label="来源URL" prop="source_url">
          <el-input v-model="form.source_url" placeholder="请输入来源URL" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择状态">
            <el-option label="待处理" value="pending" />
            <el-option label="已分配" value="assigned" />
            <el-option label="已标注" value="annotated" />
            <el-option label="已清洗" value="cleaned" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleDialogClose">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
          确定
        </el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="importDialogVisible"
      title="批量导入数据"
      width="500px"
      :before-close="handleImportClose"
    >
      <el-upload
        class="upload-dragger"
        action="/api/data/import"
        :headers="uploadHeaders"
        :show-file-list="true"
        accept=".csv,.json"
        :before-upload="beforeUpload"
        @success="handleUploadSuccess"
        @error="handleUploadError"
        drag
      >
        <el-icon class="el-icon--upload"><upload /></el-icon>
        <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">
            支持CSV和JSON格式，CSV需包含"标题"、"内容"、"来源链接"三列
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="importDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Upload, Download } from '@element-plus/icons-vue'
import request from '@/utils/request'
import axios from 'axios'

const dataList = ref([])
const loading = ref(false)
const submitLoading = ref(false)
const keyword = ref('')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const selectedIds = ref([])

// 游标分页映射：页码 -> 下一页起始ID
const cursorMap = ref({})

const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

const dialogVisible = ref(false)
const dialogTitle = ref('新增数据')
const formRef = ref(null)
const isEdit = ref(false)
const importDialogVisible = ref(false)

const form = reactive({
  id: null,
  title: '',
  content: '',
  source_url: '',
  status: 'pending'
})

const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入内容', trigger: 'blur' }]
}

const getStatusTagType = (status) => {
  const types = {
    pending: 'info',
    assigned: 'warning',
    annotated: 'success',
    cleaned: 'primary'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待处理',
    assigned: '已分配',
    annotated: '已标注',
    cleaned: '已清洗'
  }
  return texts[status] || status
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = { page: page.value, per_page: pageSize.value }
    
    // 判断是否使用游标分页：无筛选条件（keyword为空）
    const useCursorPagination = !keyword.value
    
    if (keyword.value) {
      // 有筛选条件：使用普通分页，清空游标映射
      params.keyword = keyword.value
      cursorMap.value = {}
    } else if (useCursorPagination) {
      // 无筛选条件：始终使用游标分页
      // 第一页发送last_id=0，确保排序一致（id.asc()）
      if (page.value === 1) {
        params.last_id = 0
      } else {
        // 后续页面：从游标映射获取上一页的游标
        const lastCursor = cursorMap.value[page.value - 1]
        if (lastCursor !== undefined) {
          params.last_id = lastCursor
        } else {
          // 游标映射中没有对应记录，降级为普通分页
          console.warn(`No cursor found for page ${page.value - 1}, falling back to normal pagination`)
        }
      }
    }

    const result = await request.get('/data', { params })
    
    // 优先使用新格式data，兼容旧格式items
    dataList.value = result.data || result.items || []
    total.value = result.total || 0
    
    // 保存当前页的下一页游标（用于下一页请求）
    if (result.next_cursor !== undefined) {
      cursorMap.value[page.value] = result.next_cursor
    }
    
    // 如果游标分页返回空数据但total不为0，说明游标失效，降级为普通分页
    if (useCursorPagination && dataList.value.length === 0 && total.value > 0) {
      console.warn('Cursor pagination failed, falling back to normal pagination')
      cursorMap.value = {}
      params.last_id = undefined
      const fallbackResult = await request.get('/data', { params })
      dataList.value = fallbackResult.data || fallbackResult.items || []
      total.value = fallbackResult.total || 0
    }
  } catch (error) {
    console.error('Failed to fetch data:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  page.value = 1
  cursorMap.value = {}
  fetchData()
}

const handleSelectionChange = (val) => {
  selectedIds.value = val.map(item => item.id)
}

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增数据'
  Object.assign(form, { id: null, title: '', content: '', source_url: '', status: 'pending' })
  formRef.value?.resetFields()
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  dialogTitle.value = '编辑数据'
  Object.assign(form, {
    id: row.id,
    title: row.title,
    content: row.content,
    source_url: row.source_url || '',
    status: row.status
  })
  dialogVisible.value = true
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这条数据吗？', '提示', { type: 'warning' })
    await request.delete(`/data/${id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete:', error)
    }
  }
}

const handleBatchDelete = async () => {
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedIds.value.length} 条数据吗？`, '提示', { type: 'warning' })
    await request.delete('/data/batch', { data: { ids: selectedIds.value } })
    ElMessage.success('批量删除成功')
    selectedIds.value = []
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to batch delete:', error)
    }
  }
}

const handleSubmit = async () => {
  await formRef.value.validate().then(async () => {
    submitLoading.value = true
    try {
      if (isEdit.value) {
        await request.put(`/data/${form.id}`, form)
        ElMessage.success('更新成功')
      } else {
        await request.post('/data', form)
        ElMessage.success('创建成功')
      }
      dialogVisible.value = false
      fetchData()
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

const beforeUpload = (file) => {
  const isCSV = file.name.toLowerCase().endsWith('.csv')
  const isJSON = file.name.toLowerCase().endsWith('.json')
  if (!isCSV && !isJSON) {
    ElMessage.error('只能上传CSV或JSON文件')
    return false
  }
  const isLt10M = file.size / 1024 / 1024 < 10
  if (!isLt10M) {
    ElMessage.error('文件大小不能超过10MB')
    return false
  }
  return true
}

const handleUploadSuccess = (response) => {
  if (response.inserted_count > 0) {
    ElMessage.success(`成功导入 ${response.inserted_count} 条数据`)
    if (response.skipped_count > 0) {
      ElMessage.warning(`跳过 ${response.skipped_count} 条数据（缺少标题或内容）`)
    }
    fetchData()
  } else {
    ElMessage.warning('没有成功导入任何数据')
  }
}

const handleUploadError = (error) => {
  ElMessage.error('导入失败，请重试')
  console.error('Upload error:', error)
}

const handleImportClose = () => {
  importDialogVisible.value = false
}

const handleExport = async () => {
  try {
    const params = {}
    if (keyword.value) params.keyword = keyword.value
    
    const token = localStorage.getItem('token')
    const response = await axios.get('/api/data/export', {
      params,
      responseType: 'blob',
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'data_export.csv')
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
  cursorMap.value = {}
  fetchData()
})
</script>

<style scoped>
.data-management {
  width: 100%;
}

.toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
}

.upload-btn :deep(.el-upload) {
  display: inline-block;
}
</style>
