<template>
  <div class="scoring-management">
    <div class="page-header">
      <h2>评分管理</h2>
      <el-select v-model="selectedSimulation" placeholder="选择模拟" style="width: 200px" @change="onSimulationChange">
        <el-option v-for="sim in simulations" :key="sim.id" :label="sim.name" :value="sim.id" />
      </el-select>
      <el-select v-model="selectedRound" placeholder="选择回合" style="width: 150px; margin-left: 10px" @change="onRoundChange">
        <el-option label="综合评分" :value="null" />
        <el-option v-for="round in availableRounds" :key="round" :label="`第${round}回合`" :value="round" />
      </el-select>
      <el-button type="primary" style="margin-left: 10px" @click="exportScores">
        <el-icon><Download /></el-icon> 导出成绩
      </el-button>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #ecf5ff; color: #409eff">
            <el-icon size="24"><User /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">参评团队</div>
            <div class="stat-value">{{ rankings.length }} 支</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #f0f9eb; color: #67c23a">
            <el-icon size="24"><Money /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">最高利润(万元)</div>
            <div class="stat-value">{{ maxProfit }}</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #fdf6ec; color: #e6a23c">
            <el-icon size="24"><Star /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">最高得分</div>
            <div class="stat-value">{{ maxScore }}</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #fef0f0; color: #f56c6c">
            <el-icon size="24"><Trophy /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">平均分</div>
            <div class="stat-value">{{ avgScore }}</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-card v-loading="loading">
      <template #header>
        <span>评分列表</span>
      </template>
      <el-table :data="rankings" @row-click="viewDetail">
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
        <el-table-column prop="team_info.name" label="团队" width="150" />
        <el-table-column prop="cumulative_profit" label="累计利润(万元)" width="130" sortable>
          <template #default="{ row }">
            <span :class="{ 'text-danger': row.cumulative_profit < 0 }">
              {{ row.cumulative_profit }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="profit_score" label="利润得分" sortable />
        <el-table-column prop="market_score" label="市场得分" sortable />
        <el-table-column prop="satisfaction_score" label="满意度得分" sortable />
        <el-table-column prop="growth_score" label="发展潜力" sortable />
        <el-table-column prop="total_score" label="综合得分" width="100" sortable>
          <template #default="{ row }">
            <el-tag type="primary" size="small">{{ row.total_score }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="comment" label="教师评语" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.comment">{{ row.comment }}</span>
            <span v-else style="color: #909399">未点评</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click.stop="addComment(row)">
              点评
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="detailDialogVisible" title="团队评分详情" width="800px">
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
          <el-descriptions-item label="发展潜力">{{ selectedTeam.growth_score || '-' }}</el-descriptions-item>
        </el-descriptions>

        <el-divider content-position="left">各回合表现</el-divider>
        <el-table :data="selectedTeam.round_scores || []" size="small">
          <el-table-column prop="round" label="回合" width="80" />
          <el-table-column prop="profit" label="利润(万元)" />
          <el-table-column prop="market_share" label="市场份额(%)" />
          <el-table-column prop="satisfaction" label="满意度" />
          <el-table-column prop="score" label="回合得分" />
        </el-table>

        <el-divider content-position="left">综合评价</el-divider>
        <el-alert
          v-if="selectedTeam.evaluation"
          :title="`最终评价：${selectedTeam.evaluation}`"
          type="success"
          :closable="false"
        />
        <el-alert
          v-else
          title="暂无最终评价"
          type="info"
          :closable="false"
        />
      </div>
    </el-dialog>

    <el-dialog v-model="commentDialogVisible" title="教师点评" width="500px">
      <el-form label-width="80px">
        <el-form-item label="当前评语">
          <el-input v-model="currentComment" type="textarea" :rows="5" placeholder="请输入评语" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="commentDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveComment">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import { useSimulationStore } from '@/store'
import { scoringAPI } from '@/api'

const simulationStore = useSimulationStore()

const loading = ref(false)
const saving = ref(false)
const simulations = ref([])
const selectedSimulation = ref(null)
const selectedRound = ref(null)
const rankings = ref([])
const detailDialogVisible = ref(false)
const commentDialogVisible = ref(false)
const selectedTeam = ref(null)
const currentComment = ref('')
const currentScoreId = ref(null)

const availableRounds = computed(() => {
  const sim = simulations.value.find(s => s.id === selectedSimulation.value)
  if (!sim) return []
  const rounds = []
  for (let i = 1; i <= sim.current_round; i++) {
    rounds.push(i)
  }
  return rounds
})

const maxProfit = computed(() => {
  if (!rankings.value.length) return '-'
  return Math.max(...rankings.value.map(r => parseFloat(r.cumulative_profit) || 0)).toFixed(1)
})

const maxScore = computed(() => {
  if (!rankings.value.length) return '-'
  return Math.max(...rankings.value.map(r => parseFloat(r.total_score) || 0)).toFixed(1)
})

const avgScore = computed(() => {
  if (!rankings.value.length) return '-'
  const sum = rankings.value.reduce((acc, r) => acc + (parseFloat(r.total_score) || 0), 0)
  return (sum / rankings.value.length).toFixed(1)
})

const fetchSimulations = async () => {
  try {
    const res = await simulationStore.fetchSimulations()
    simulations.value = res
    if (res.length > 0) {
      selectedSimulation.value = res[0].id
      onSimulationChange(res[0].id)
    }
  } catch (error) {}
}

const onSimulationChange = async (simId) => {
  if (!simId) return
  selectedRound.value = null
  await fetchRanking(simId)
}

const onRoundChange = async () => {
  await fetchRanking(selectedSimulation.value)
}

const fetchRanking = async (simId) => {
  loading.value = true
  try {
    const params = { simulation_id: simId }
    if (selectedRound.value) {
      params.round = selectedRound.value
    }
    const res = await simulationStore.getRanking(params)
    rankings.value = res
  } finally {
    loading.value = false
  }
}

const viewDetail = (row) => {
  selectedTeam.value = row
  detailDialogVisible.value = true
}

const addComment = (row) => {
  currentScoreId.value = row.id
  currentComment.value = row.comment || ''
  commentDialogVisible.value = true
}

const saveComment = async () => {
  try {
    saving.value = true
    await scoringAPI.addComment(currentScoreId.value, { comment: currentComment.value })
    ElMessage.success('保存成功')
    commentDialogVisible.value = false
    fetchRanking(selectedSimulation.value)
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

const exportScores = async () => {
  if (!selectedSimulation.value) {
    ElMessage.warning('请先选择模拟')
    return
  }
  try {
    const res = await scoringAPI.exportScores({ simulation_id: selectedSimulation.value })
    ElMessage.success('导出成功')
    console.log('Export data:', res)
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

onMounted(() => {
  fetchSimulations()
})
</script>

<style lang="scss" scoped>
.scoring-management {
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

  .rank-cell {
    font-size: 18px;
    font-weight: 600;
    text-align: center;
  }
}
</style>
