<template>
  <div class="simulation-list">
    <div class="page-header">
      <h2>模拟经营</h2>
    </div>

    <el-card v-loading="loading">
      <el-table :data="simulations" @row-click="handleRowClick" style="cursor: pointer">
        <el-table-column prop="name" label="模拟名称" />
        <el-table-column prop="class_info.name" label="所属班级" />
        <el-table-column prop="current_round" label="当前回合">
          <template #default="{ row }">
            第 {{ row.current_round }} / {{ row.config?.total_rounds }} 回合
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)">
              {{ statusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="decision_deadline" label="决策截止时间">
          <template #default="{ row }">
            {{ row.decision_deadline ? formatDate(row.decision_deadline) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click.stop="goToDetail(row.id)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useSimulationStore } from '@/store'
import dayjs from 'dayjs'

const router = useRouter()
const simulationStore = useSimulationStore()

const loading = ref(false)
const simulations = ref([])

const statusTagType = (status) => {
  const types = {
    draft: 'info',
    in_progress: 'success',
    paused: 'warning',
    completed: 'danger'
  }
  return types[status] || 'info'
}

const statusText = (status) => {
  const texts = {
    draft: '未开始',
    in_progress: '进行中',
    paused: '已暂停',
    completed: '已完成'
  }
  return texts[status] || status
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

const fetchSimulations = async () => {
  loading.value = true
  try {
    const res = await simulationStore.fetchMySimulations()
    simulations.value = res
  } finally {
    loading.value = false
  }
}

const handleRowClick = (row) => {
  goToDetail(row.id)
}

const goToDetail = (id) => {
  router.push(`/simulation/${id}`)
}

onMounted(() => {
  fetchSimulations()
})
</script>

<style lang="scss" scoped>
.simulation-list {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;

    h2 {
      margin: 0;
      font-size: 20px;
      color: #303133;
    }
  }
}
</style>
