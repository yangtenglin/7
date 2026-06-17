<template>
  <div class="dashboard">
    <div class="page-header">
      <h2>数据看板</h2>
      <el-select v-model="selectedSimulation" placeholder="选择模拟" style="width: 200px" @change="onSimulationChange">
        <el-option v-for="sim in simulations" :key="sim.id" :label="sim.name" :value="sim.id" />
      </el-select>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #ecf5ff; color: #409eff">
            <el-icon size="24"><Money /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">累计利润(万元)</div>
            <div class="stat-value" :class="{ 'text-danger': latestResult?.cumulative_profit < 0 }">
              {{ latestResult?.cumulative_profit || '-' }}
            </div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #f0f9eb; color: #67c23a">
            <el-icon size="24"><PieChart /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">市场份额(%)</div>
            <div class="stat-value">{{ latestResult?.market_share || '-' }}</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #fdf6ec; color: #e6a23c">
            <el-icon size="24"><Star /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">客户满意度</div>
            <div class="stat-value">{{ latestResult?.customer_satisfaction || '-' }}</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #fef0f0; color: #f56c6c">
            <el-icon size="24"><Trophy /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">当前排名</div>
            <div class="stat-value">第{{ currentRank || '-' }}名</div>
            <div class="stat-trend" :class="rankChangeClass">
              <el-icon><component :is="rankChangeIcon" /></el-icon>
              {{ rankChangeText }}
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>利润趋势</span>
          </template>
          <v-chart :option="profitChartOption" style="height: 350px" autoresize />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>市场份额对比</span>
          </template>
          <v-chart :option="marketShareChartOption" style="height: 350px" autoresize />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>客户满意度趋势</span>
          </template>
          <v-chart :option="satisfactionChartOption" style="height: 350px" autoresize />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>排名变化趋势</span>
          </template>
          <v-chart :option="rankingChartOption" style="height: 350px" autoresize />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>各团队经营数据对比</span>
          </template>
          <el-table :data="roundResults" v-loading="loading">
            <el-table-column prop="team_info.name" label="团队" />
            <el-table-column prop="total_revenue" label="总收入(万元)" sortable />
            <el-table-column prop="total_cost" label="总成本(万元)" sortable />
            <el-table-column prop="net_profit" label="净利润(万元)" sortable>
              <template #default="{ row }">
                <span :class="{ 'text-danger': row.net_profit < 0 }">{{ row.net_profit }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="market_share" label="市场份额(%)" sortable />
            <el-table-column prop="customer_satisfaction" label="满意度" sortable />
            <el-table-column prop="occupancy_rate" label="入住率(%)" sortable />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useSimulationStore, useUserStore } from '@/store'
import { VChart } from '@/utils/echarts'

const simulationStore = useSimulationStore()
const userStore = useUserStore()

const simulations = ref([])
const selectedSimulation = ref(null)
const loading = ref(false)
const myTeamId = ref(null)
const myResults = ref([])
const latestResult = ref(null)
const latestScore = ref(null)
const roundResults = ref([])
const comparisonData = ref([])
const rankingTrend = ref([])

const currentRank = computed(() => latestScore.value?.rank)
const rankChange = computed(() => latestScore.value?.rank_change || 0)
const rankChangeClass = computed(() => rankChange.value > 0 ? 'up' : rankChange.value < 0 ? 'down' : '')
const rankChangeIcon = computed(() => rankChange.value > 0 ? 'CaretTop' : rankChange.value < 0 ? 'CaretBottom' : 'Minus')
const rankChangeText = computed(() => {
  if (rankChange.value > 0) return `上升${rankChange.value}位`
  if (rankChange.value < 0) return `下降${Math.abs(rankChange.value)}位`
  return '排名不变'
})

const myTeamIdFromStore = computed(() => {
  const teams = simulationStore.teams
  if (userStore.isStudent) {
    const myTeam = teams.find(t =>
      t.members?.some(m => m.id === userStore.userInfo?.id)
    )
    return myTeam?.id
  }
  return null
})

const profitChartOption = computed(() => {
  const rounds = myResults.value.map(r => `第${r.round_info?.round_number || r.round?.round_number}回合`)
  const profits = myResults.value.map(r => parseFloat(r.net_profit))
  const cumulative = myResults.value.map(r => parseFloat(r.cumulative_profit))

  return {
    tooltip: { trigger: 'axis' },
    legend: { data: ['单回合利润', '累计利润'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: rounds },
    yAxis: { type: 'value', name: '万元' },
    series: [
      { name: '单回合利润', type: 'bar', data: profits, itemStyle: { color: '#409eff' } },
      { name: '累计利润', type: 'line', data: cumulative, smooth: true, itemStyle: { color: '#67c23a' } }
    ]
  }
})

const marketShareChartOption = computed(() => {
  if (!comparisonData.value.length) return {}

  const latestRound = comparisonData.value[0]?.rounds?.length
  const data = comparisonData.value.map(team => ({
    name: team.team_name,
    value: team.rounds?.[latestRound - 1]?.market_share || 0
  }))

  return {
    tooltip: { trigger: 'item', formatter: '{b}: {c}%' },
    legend: { type: 'scroll', orient: 'vertical', left: 'left' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: false, position: 'center' },
      emphasis: { label: { show: true, fontSize: 20, fontWeight: 'bold' } },
      labelLine: { show: false },
      data: data
    }]
  }
})

const satisfactionChartOption = computed(() => {
  const rounds = myResults.value.map(r => `第${r.round_info?.round_number || r.round?.round_number}回合`)
  const satisfaction = myResults.value.map(r => r.customer_satisfaction)
  const serviceQuality = myResults.value.map(r => r.service_quality)

  return {
    tooltip: { trigger: 'axis' },
    legend: { data: ['客户满意度', '服务质量'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: rounds },
    yAxis: { type: 'value', min: 0, max: 100, name: '分数' },
    series: [
      { name: '客户满意度', type: 'line', data: satisfaction, smooth: true, itemStyle: { color: '#e6a23c' }, areaStyle: { opacity: 0.1 } },
      { name: '服务质量', type: 'line', data: serviceQuality, smooth: true, itemStyle: { color: '#909399' }, areaStyle: { opacity: 0.1 } }
    ]
  }
})

const rankingChartOption = computed(() => {
  if (!rankingTrend.value.length) return {}

  const myTrend = rankingTrend.value.find(t => t.team_id === myTeamId.value)
  if (!myTrend) return {}

  const rounds = myTrend.ranks.map(r => `第${r.round}回合`)
  const ranks = myTrend.ranks.map(r => r.rank)

  return {
    tooltip: { trigger: 'axis' },
    legend: { data: ['我的排名'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: rounds },
    yAxis: { type: 'value', inverse: true, name: '排名', min: 1 },
    series: [{
      name: '我的排名',
      type: 'line',
      data: ranks,
      smooth: true,
      itemStyle: { color: '#f56c6c' },
      symbol: 'circle',
      symbolSize: 10
    }]
  }
})

const fetchSimulations = async () => {
  try {
    const res = await simulationStore.fetchMySimulations()
    simulations.value = res
    if (res.length > 0) {
      selectedSimulation.value = res[0].id
      onSimulationChange(res[0].id)
    }
  } catch (error) {}
}

const onSimulationChange = async (simId) => {
  if (!simId) return
  loading.value = true
  try {
    await simulationStore.fetchTeams()
    myTeamId.value = myTeamIdFromStore.value

    await Promise.all([
      simulationStore.fetchRounds(simId),
      fetchMyResults(simId),
      fetchRoundResults(simId),
      fetchComparison(simId),
      fetchRanking(simId),
      fetchRankingTrend(simId)
    ])
  } finally {
    loading.value = false
  }
}

const fetchMyResults = async (simId) => {
  if (!myTeamId.value) return
  try {
    const res = await simulationStore.getMyResults({ team_id: myTeamId.value, simulation_id: simId })
    myResults.value = res
    latestResult.value = res[res.length - 1]
  } catch (error) {}
}

const fetchRoundResults = async (simId) => {
  try {
    const simulation = simulations.value.find(s => s.id === simId)
    if (simulation && simulation.current_round > 1) {
      const round = simulation.current_round - 1
      const res = await simulationStore.getRoundResults({ round_id: round })
      roundResults.value = res
    }
  } catch (error) {}
}

const fetchComparison = async (simId) => {
  try {
    const res = await simulationStore.getComparison({ simulation_id: simId })
    comparisonData.value = res
  } catch (error) {}
}

const fetchRanking = async (simId) => {
  try {
    const res = await simulationStore.getRanking({ simulation_id: simId })
    const myScore = res.find(s => s.team_id === myTeamId.value)
    latestScore.value = myScore
  } catch (error) {}
}

const fetchRankingTrend = async (simId) => {
  try {
    const res = await simulationStore.getRankingTrend({ simulation_id: simId })
    rankingTrend.value = res
  } catch (error) {}
}

onMounted(() => {
  fetchSimulations()
})
</script>

<style lang="scss" scoped>
.dashboard {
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

        .stat-trend {
          font-size: 12px;
          margin-top: 5px;
          display: flex;
          align-items: center;
          gap: 3px;

          &.up { color: #67c23a; }
          &.down { color: #f56c6c; }
        }
      }
    }
  }

  .charts-row {
    margin-bottom: 20px;
  }
}
</style>
