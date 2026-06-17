<template>
  <div class="simulation-detail" v-loading="loading">
    <div class="page-header">
      <h2>{{ simulation?.name || '模拟详情' }}</h2>
      <el-button @click="goBack">返回列表</el-button>
    </div>

    <el-row :gutter="20" v-if="simulation">
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>基本信息</span>
          </template>
          <div class="info-item">
            <span class="label">所属班级：</span>
            <span class="value">{{ simulation.class_info?.name }}</span>
          </div>
          <div class="info-item">
            <span class="label">当前状态：</span>
            <el-tag :type="statusTagType(simulation.status)">
              {{ statusText(simulation.status) }}
            </el-tag>
          </div>
          <div class="info-item">
            <span class="label">当前回合：</span>
            <span class="value">第 {{ simulation.current_round }} / {{ simulation.config?.total_rounds }} 回合</span>
          </div>
          <div class="info-item">
            <span class="label">决策截止：</span>
            <span class="value">{{ simulation.decision_deadline ? formatDate(simulation.decision_deadline) : '-' }}</span>
          </div>
          <div class="info-item">
            <span class="label">市场需求：</span>
            <span class="value">{{ latestMarketCondition?.total_demand || '-' }} 间夜</span>
          </div>
          <div class="info-item">
            <span class="label">平均房价：</span>
            <span class="value">{{ latestMarketCondition?.average_price || '-' }} 元</span>
          </div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card>
          <template #header>
            <span>回合进度</span>
          </template>
          <div class="round-progress">
            <el-steps :active="simulation.current_round" finish-status="success">
              <el-step
                v-for="round in totalRounds"
                :key="round"
                :title="`第${round}回合`"
              />
            </el-steps>
          </div>
          <div class="round-list">
            <el-table :data="rounds" size="small">
              <el-table-column prop="round_number" label="回合" width="80" />
              <el-table-column prop="status" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.status === 'completed' ? 'success' : 'info'" size="small">
                    {{ row.status === 'completed' ? '已完成' : '进行中' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="market_condition.total_demand" label="市场需求" />
              <el-table-column prop="market_condition.average_price" label="平均房价" />
              <el-table-column label="操作" width="100">
                <template #default="{ row }">
                  <el-button
                    v-if="row.status === 'completed'"
                    type="primary"
                    link
                    size="small"
                    @click="viewRoundResult(row)"
                  >
                    查看结果
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20" v-if="myTeam">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>我的团队 - {{ myTeam.name }}</span>
          </template>
          <div class="team-members">
            <span class="label">成员：</span>
            <el-tag
              v-for="member in myTeam.members"
              :key="member.id"
              style="margin-right: 8px"
            >
              {{ member.full_name }}
            </el-tag>
          </div>
          <div class="team-actions" v-if="simulation?.status === 'in_progress'">
            <el-button type="primary" @click="goToDecision">提交决策</el-button>
            <el-button @click="viewRanking">查看排名</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useSimulationStore, useClassroomStore, useUserStore } from '@/store'
import dayjs from 'dayjs'

const route = useRoute()
const router = useRouter()
const simulationStore = useSimulationStore()
const classroomStore = useClassroomStore()
const userStore = useUserStore()

const loading = ref(false)
const simulation = ref(null)
const rounds = ref([])
const myTeam = ref(null)

const simulationId = computed(() => route.params.id)
const totalRounds = computed(() => simulation.value?.config?.total_rounds || 8)
const latestMarketCondition = computed(() => {
  const latestRound = rounds.value[rounds.value.length - 1]
  return latestRound?.market_condition
})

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

const fetchData = async () => {
  loading.value = true
  try {
    const [sim, roundList] = await Promise.all([
      simulationStore.fetchSimulationDetail(simulationId.value),
      simulationStore.fetchRounds(simulationId.value),
      classroomStore.fetchTeams({ class_id: simulationId.value })
    ])
    simulation.value = sim
    rounds.value = roundList

    const teams = await classroomStore.fetchTeams({ class_id: sim.class_info?.id })
    if (userStore.isStudent) {
      myTeam.value = teams.find(t =>
        t.members?.some(m => m.id === userStore.userInfo?.id)
      )
    }
  } catch (error) {
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.push('/simulations')
}

const goToDecision = () => {
  router.push('/decision')
}

const viewRanking = () => {
  router.push('/ranking')
}

const viewRoundResult = (row) => {
  ElMessage.info(`查看第${row.round_number}回合结果`)
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
.simulation-detail {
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

  .info-item {
    display: flex;
    align-items: center;
    margin-bottom: 15px;

    .label {
      width: 100px;
      color: #909399;
    }

    .value {
      flex: 1;
      color: #303133;
    }
  }

  .round-progress {
    margin-bottom: 30px;
  }

  .team-members {
    display: flex;
    align-items: center;
    margin-bottom: 15px;

    .label {
      width: 60px;
      color: #909399;
    }
  }

  .team-actions {
    display: flex;
    gap: 10px;
  }

  .mt-20 {
    margin-top: 20px;
  }
}
</style>
