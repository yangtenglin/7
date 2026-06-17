<template>
  <div class="ranking">
    <div class="page-header">
      <h2>评分排名</h2>
      <el-select v-model="selectedSimulation" placeholder="选择模拟" style="width: 200px" @change="onSimulationChange">
        <el-option v-for="sim in simulations" :key="sim.id" :label="sim.name" :value="sim.id" />
      </el-select>
      <el-select v-model="selectedRound" placeholder="选择回合" style="width: 150px; margin-left: 10px" @change="onRoundChange">
        <el-option label="最新回合" :value="null" />
        <el-option v-for="round in availableRounds" :key="round" :label="`第${round}回合`" :value="round" />
      </el-select>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #ecf5ff; color: #409eff">
            <el-icon size="24"><Trophy /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">我的排名</div>
            <div class="stat-value">第{{ myRank || '-' }}名</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #f0f9eb; color: #67c23a">
            <el-icon size="24"><Money /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">累计利润(万元)</div>
            <div class="stat-value" :class="{ 'text-danger': myScore?.cumulative_profit < 0 }">
              {{ myScore?.cumulative_profit || '-' }}
            </div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #fdf6ec; color: #e6a23c">
            <el-icon size="24"><Star /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">综合得分</div>
            <div class="stat-value">{{ myScore?.total_score || '-' }}</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #fef0f0; color: #f56c6c">
            <el-icon size="24"><Medal /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">参与团队</div>
            <div class="stat-value">{{ rankings.length }} 支</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>排名变化趋势</span>
          </template>
          <v-chart :option="rankingTrendChartOption" style="height: 350px" autoresize />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>综合得分对比</span>
          </template>
          <v-chart :option="scoreChartOption" style="height: 350px" autoresize />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>排行榜</span>
          </template>
          <el-table :data="rankings" v-loading="loading" :row-class-name="rowClassName">
            <el-table-column prop="rank" label="排名" width="80">
              <template #default="{ row }">
                <div class="rank-cell">
                  <span v-if="row.rank === 1" class="rank-1">🥇</span>
                  <span v-else-if="row.rank === 2" class="rank-2">🥈</span>
                  <span v-else-if="row.rank === 3" class="rank-3">🥉</span>
                  <span v-else>{{ row.rank }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="team_info.name" label="团队" />
            <el-table-column prop="cumulative_profit" label="累计利润(万元)" sortable>
              <template #default="{ row }">
                <span :class="{ 'text-danger': row.cumulative_profit < 0 }">
                  {{ row.cumulative_profit }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="avg_market_share" label="平均市场份额(%)" sortable />
            <el-table-column prop="avg_satisfaction" label="平均满意度" sortable />
            <el-table-column prop="profit_score" label="利润得分" sortable />
            <el-table-column prop="market_score" label="市场得分" sortable />
            <el-table-column prop="satisfaction_score" label="满意度得分" sortable />
            <el-table-column prop="total_score" label="综合得分" sortable width="100">
              <template #default="{ row }">
                <el-tag type="primary" size="small">{{ row.total_score }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewDetail(row)">
                  详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="detailDialogVisible" title="团队详情" width="700px">
      <div v-if="selectedTeam">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="团队名称">{{ selectedTeam.team_info?.name }}</el-descriptions-item>
          <el-descriptions-item label="当前排名">第{{ selectedTeam.rank }}名</el-descriptions-item>
          <el-descriptions-item label="累计利润(万元)">
            <span :class="{ 'text-danger': selectedTeam.cumulative_profit < 0 }">
              {{ selectedTeam.cumulative_profit }}
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="综合得分">{{ selectedTeam.total_score }}</el-descriptions-item>
          <el-descriptions-item label="利润得分">{{ selectedTeam.profit_score }}</el-descriptions-item>
          <el-descriptions-item label="市场得分">{{ selectedTeam.market_score }}</el-descriptions-item>
          <el-descriptions-item label="满意度得分">{{ selectedTeam.satisfaction_score }}</el-descriptions-item>
          <el-descriptions-item label="发展潜力得分">{{ selectedTeam.growth_score || '-' }}</el-descriptions-item>
        </el-descriptions>

        <el-divider content-position="left">各回合表现</el-divider>
        <el-table :data="selectedTeam.round_scores || []" size="small">
          <el-table-column prop="round" label="回合" width="80" />
          <el-table-column prop="profit" label="利润(万元)" />
          <el-table-column prop="market_share" label="市场份额(%)" />
          <el-table-column prop="satisfaction" label="满意度" />
          <el-table-column prop="score" label="回合得分" />
        </el-table>

        <el-divider content-position="left" v-if="selectedTeam.comment">教师评语</el-divider>
        <el-alert v-if="selectedTeam.comment" :title="selectedTeam.comment" type="info" :closable="false" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useSimulationStore, useClassroomStore, useUserStore } from '@/store'
import { VChart } from '@/utils/echarts'

const simulationStore = useSimulationStore()
const classroomStore = useClassroomStore()
const userStore = useUserStore()

const loading = ref(false)
const simulations = ref([])
const selectedSimulation = ref(null)
const selectedRound = ref(null)
const rankings = ref([])
const rankingTrend = ref([])
const myTeamId = ref(null)
const detailDialogVisible = ref(false)
const selectedTeam = ref(null)

const availableRounds = computed(() => {
  const sim = simulations.value.find(s => s.id === selectedSimulation.value)
  if (!sim) return []
  const rounds = []
  for (let i = 1; i <= sim.current_round; i++) {
    rounds.push(i)
  }
  return rounds
})

const myScore = computed(() => {
  return rankings.value.find(r => r.team_info?.id === myTeamId.value)
})

const myRank = computed(() => myScore.value?.rank)

const rankingTrendChartOption = computed(() => {
  if (!rankingTrend.value.length) return {}

  const rounds = rankingTrend.value[0]?.ranks?.map(r => `第${r.round}回合`) || []
  const series = rankingTrend.value.map(team => {
    const isMine = team.team_id === myTeamId.value
    return {
      name: team.team_name,
      type: 'line',
      data: team.ranks?.map(r => r.rank) || [],
      smooth: true,
      lineStyle: {
        width: isMine ? 3 : 1
      },
      itemStyle: {
        color: isMine ? '#f56c6c' : undefined
      }
    }
  })

  return {
    tooltip: { trigger: 'axis' },
    legend: { type: 'scroll', data: rankingTrend.value.map(t => t.team_name) },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: rounds },
    yAxis: { type: 'value', inverse: true, name: '排名', min: 1 },
    series: series
  }
})

const scoreChartOption = computed(() => {
  if (!rankings.value.length) return {}

  const teams = rankings.value.map(r => r.team_info?.name)
  const profitScores = rankings.value.map(r => r.profit_score)
  const marketScores = rankings.value.map(r => r.market_score)
  const satisfactionScores = rankings.value.map(r => r.satisfaction_score)

  return {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['利润得分', '市场得分', '满意度得分'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: teams, axisLabel: { rotate: 30 } },
    yAxis: { type: 'value', name: '得分', max: 100 },
    series: [
      { name: '利润得分', type: 'bar', data: profitScores, itemStyle: { color: '#409eff' } },
      { name: '市场得分', type: 'bar', data: marketScores, itemStyle: { color: '#67c23a' } },
      { name: '满意度得分', type: 'bar', data: satisfactionScores, itemStyle: { color: '#e6a23c' } }
    ]
  }
})

const fetchSimulations = async () => {
  try {
    const res = await simulationStore.fetchMySimulations()
    simulations.value = res
    const activeSim = res.find(s => s.status === 'in_progress') || res[0]
    if (activeSim) {
      selectedSimulation.value = activeSim.id
      onSimulationChange(activeSim.id)
    }
  } catch (error) {}
}

const onSimulationChange = async (simId) => {
  if (!simId) return
  loading.value = true
  try {
    const teams = await classroomStore.fetchTeams({ class_id: simId })
    if (userStore.isStudent) {
      const myTeam = teams.find(t =>
        t.members?.some(m => m.id === userStore.userInfo?.id)
      )
      myTeamId.value = myTeam?.id
    }

    await Promise.all([
      fetchRanking(simId),
      fetchRankingTrend(simId)
    ])
  } finally {
    loading.value = false
  }
}

const onRoundChange = async () => {
  if (!selectedSimulation.value) return
  await fetchRanking(selectedSimulation.value)
}

const fetchRanking = async (simId) => {
  try {
    const params = { simulation_id: simId }
    if (selectedRound.value) {
      params.round = selectedRound.value
    }
    const res = await simulationStore.getRanking(params)
    rankings.value = res
  } catch (error) {}
}

const fetchRankingTrend = async (simId) => {
  try {
    const res = await simulationStore.getRankingTrend({ simulation_id: simId })
    rankingTrend.value = res
  } catch (error) {}
}

const rowClassName = ({ row }) => {
  if (row.team_info?.id === myTeamId.value) {
    return 'my-team-row'
  }
  return ''
}

const viewDetail = (row) => {
  selectedTeam.value = row
  detailDialogVisible.value = true
}

onMounted(() => {
  fetchSimulations()
})
</script>

<style lang="scss" scoped>
.ranking {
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

  .stats-row {
    margin-bottom: 20px;

    .stat-card {
      display: flex;
      align-items: center;
      background: #fff;
      padding: 20px;
      border-radius: 8px;
      box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);

      .stat-icon {
        width: 60px;
        height: 60px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-right: 15px;
      }

      .stat-content {
        flex: 1;

        .stat-label {
          font-size: 14px;
          color: #909399;
          margin-bottom: 5px;
        }

        .stat-value {
          font-size: 24px;
          font-weight: 600;
          color: #303133;
        }
      }
    }
  }

  .charts-row {
    margin-bottom: 20px;
  }

  .rank-cell {
    font-size: 18px;
    font-weight: 600;
    text-align: center;
  }

  :deep(.my-team-row) {
    background-color: #ecf5ff !important;

    td {
      background-color: #ecf5ff !important;
    }
  }
}
</style>
