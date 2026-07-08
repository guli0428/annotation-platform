<template>
  <div class="history-container">
    <n-card title="标注历史">
      <n-data-table
        :columns="columns"
        :data="annotations"
        :loading="loading"
        :pagination="pagination"
      />
    </n-card>
  </div>
</template>

<script setup>
import { ref, h, onMounted } from 'vue'
import { NTag } from 'naive-ui'
import request from '@/api/request'

const annotations = ref([])
const loading = ref(false)

const pagination = ref({
  pageSize: 10
})

const getScoreTag = (score) => {
  if (!score) return { type: 'default', text: '未评分' }
  if (score >= 80) return { type: 'success', text: score }
  if (score >= 60) return { type: 'warning', text: score }
  return { type: 'error', text: score }
}

const columns = [
  {
    title: '任务ID',
    key: 'task_id'
  },
  {
    title: '数据ID',
    key: 'data_id'
  },
  {
    title: '标注结果',
    key: 'label',
    ellipsis: { tooltip: true }
  },
  {
    title: '提交时间',
    key: 'submitted_at'
  },
  {
    title: '质量分数',
    key: 'quality_score',
    render: (row) => {
      const tag = getScoreTag(row.quality_score)
      return h(NTag, { type: tag.type }, { default: () => tag.text })
    }
  }
]

const fetchAnnotations = async () => {
  loading.value = true
  try {
    const result = await request.get('/annotations/my')
    annotations.value = result.items || []
  } catch (error) {
    console.error('Failed to fetch annotations:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchAnnotations()
})
</script>

<style scoped>
.history-container {
  width: 100%;
}
</style>