<template>
  <div class="decision-submit">
    <div class="page-header">
      <h2>决策提交</h2>
      <el-select v-model="selectedSimulation" placeholder="选择模拟" style="width: 200px" @change="onSimulationChange">
        <el-option v-for="sim in simulations" :key="sim.id" :label="sim.name" :value="sim.id" />
      </el-select>
    </div>

    <el-row :gutter="20" v-if="currentSimulation">
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>当前状态</span>
          </template>
          <div class="status-item">
            <span class="label">模拟名称：</span>
            <span class="value">{{ currentSimulation.name }}</span>
          </div>
          <div class="status-item">
            <span class="label">当前回合：</span>
            <span class="value">第 {{ currentSimulation.current_round }} 回合</span>
          </div>
          <div class="status-item">
            <span class="label">我的团队：</span>
            <span class="value">{{ myTeam?.name || '-' }}</span>
          </div>
          <div class="status-item">
            <span class="label">截止时间：</span>
            <span class="value">{{ currentSimulation.decision_deadline ? formatDate(currentSimulation.decision_deadline) : '-' }}</span>
          </div>
          <div class="status-item" v-if="currentRound">
            <span class="label">市场需求：</span>
            <span class="value">{{ currentRound.market_condition?.total_demand || '-' }} 间夜</span>
          </div>
          <div class="status-item" v-if="currentRound">
            <span class="label">平均房价：</span>
            <span class="value">{{ currentRound.market_condition?.average_price || '-' }} 元</span>
          </div>
          <div class="status-item" v-if="isSubmitted">
            <el-tag type="success">已提交本回合决策</el-tag>
          </div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card>
          <template #header>
            <span>经营决策</span>
            <span v-if="isSubmitted" style="color: #67c23a; margin-left: 10px">
              <el-icon><Check /></el-icon> 已提交
            </span>
          </template>

          <el-form
            ref="decisionFormRef"
            :model="decisionForm"
            :rules="decisionRules"
            label-width="120px"
            v-loading="submitting"
          >
            <el-divider content-position="left">定价策略</el-divider>
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="标准房价(元)" prop="standard_price">
                  <el-input-number
                    v-model="decisionForm.standard_price"
                    :min="100"
                    :max="2000"
                    :step="10"
                    style="width: 100%"
                    :disabled="isSubmitted || !canSubmit"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="折扣力度(%)" prop="discount">
                  <el-input-number
                    v-model="decisionForm.discount"
                    :min="0"
                    :max="50"
                    :step="1"
                    style="width: 100%"
                    :disabled="isSubmitted || !canSubmit"
                  />
                </el-form-item>
              </el-col>
            </el-row>

            <el-divider content-position="left">服务投入</el-divider>
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="服务质量投入(万元)" prop="service_investment">
                  <el-input-number
                    v-model="decisionForm.service_investment"
                    :min="0"
                    :max="100"
                    :step="0.5"
                    :precision="1"
                    style="width: 100%"
                    :disabled="isSubmitted || !canSubmit"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="员工培训(万元)" prop="staff_training">
                  <el-input-number
                    v-model="decisionForm.staff_training"
                    :min="0"
                    :max="50"
                    :step="0.5"
                    :precision="1"
                    style="width: 100%"
                    :disabled="isSubmitted || !canSubmit"
                  />
                </el-form-item>
              </el-col>
            </el-row>

            <el-divider content-position="left">市场营销</el-divider>
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="广告投放(万元)" prop="advertising">
                  <el-input-number
                    v-model="decisionForm.advertising"
                    :min="0"
                    :max="100"
                    :step="0.5"
                    :precision="1"
                    style="width: 100%"
                    :disabled="isSubmitted || !canSubmit"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="渠道拓展(万元)" prop="channel_expansion">
                  <el-input-number
                    v-model="decisionForm.channel_expansion"
                    :min="0"
                    :max="50"
                    :step="0.5"
                    :precision="1"
                    style="width: 100%"
                    :disabled="isSubmitted || !canSubmit"
                  />
                </el-form-item>
              </el-col>
            </el-row>

            <el-divider content-position="left">运营管理</el-divider>
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="房间数量" prop="room_count">
                  <el-input-number
                    v-model="decisionForm.room_count"
                    :min="50"
                    :max="500"
                    :step="10"
                    style="width: 100%"
                    :disabled="isSubmitted || !canSubmit"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="维护成本(万元)" prop="maintenance_cost">
                  <el-input-number
                    v-model="decisionForm.maintenance_cost"
                    :min="0"
                    :max="30"
                    :step="0.5"
                    :precision="1"
                    style="width: 100%"
                    :disabled="isSubmitted || !canSubmit"
                  />
                </el-form-item>
              </el-col>
            </el-row>

            <el-divider content-position="left">预计成本</el-divider>
            <el-alert
              :title="`本回合预计总投入：${totalCost.toFixed(1)} 万元`"
              type="info"
              :closable="false"
              style="margin-bottom: 20px"
            />

            <el-form-item>
              <el-button
                type="primary"
                :loading="submitting"
                :disabled="isSubmitted || !canSubmit"
                @click="submitDecision"
              >
                提交决策
              </el-button>
              <el-button
                v-if="isSubmitted"
                type="warning"
                @click="loadMyDecision"
              >
                查看已提交决策
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20" v-if="previousResults.length > 0">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>上回合经营结果</span>
          </template>
          <el-table :data="previousResults" size="small">
            <el-table-column prop="round_info.round_number" label="回合" width="80" />
            <el-table-column prop="total_revenue" label="总收入(万元)" sortable />
            <el-table-column prop="total_cost" label="总成本(万元)" sortable />
            <el-table-column prop="net_profit" label="净利润(万元)" sortable>
              <template #default="{ row }">
                <span :class="{ 'text-danger': row.net_profit < 0 }">{{ row.net_profit }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="occupancy_rate" label="入住率(%)" sortable />
            <el-table-column prop="market_share" label="市场份额(%)" sortable />
            <el-table-column prop="customer_satisfaction" label="满意度" sortable />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Check } from '@element-plus/icons-vue'
import { useSimulationStore, useClassroomStore, useUserStore } from '@/store'
import dayjs from 'dayjs'

const simulationStore = useSimulationStore()
const classroomStore = useClassroomStore()
const userStore = useUserStore()

const simulations = ref([])
const selectedSimulation = ref(null)
const currentSimulation = ref(null)
const currentRound = ref(null)
const myTeam = ref(null)
const isSubmitted = ref(false)
const submitting = ref(false)
const previousResults = ref([])

const decisionFormRef = ref()
const decisionForm = ref({
  standard_price: 398,
  discount: 0,
  service_investment: 10,
  staff_training: 5,
  advertising: 15,
  channel_expansion: 5,
  room_count: 200,
  maintenance_cost: 5
})

const decisionRules = {
  standard_price: [{ required: true, message: '请输入标准房价', trigger: 'blur' }],
  service_investment: [{ required: true, message: '请输入服务质量投入', trigger: 'blur' }],
  advertising: [{ required: true, message: '请输入广告投放', trigger: 'blur' }],
  room_count: [{ required: true, message: '请输入房间数量', trigger: 'blur' }]
}

const totalCost = computed(() => {
  return parseFloat(decisionForm.value.service_investment || 0) +
    parseFloat(decisionForm.value.staff_training || 0) +
    parseFloat(decisionForm.value.advertising || 0) +
    parseFloat(decisionForm.value.channel_expansion || 0) +
    parseFloat(decisionForm.value.maintenance_cost || 0)
})

const canSubmit = computed(() => {
  return currentSimulation.value?.status === 'in_progress' &&
    currentSimulation.value?.current_round > 0 &&
    myTeam.value
})

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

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
  try {
    const [sim, teams] = await Promise.all([
      simulationStore.fetchSimulationDetail(simId),
      classroomStore.fetchTeams({ class_id: sim.class_info?.id })
    ])
    currentSimulation.value = sim

    if (userStore.isStudent) {
      myTeam.value = teams.find(t =>
        t.members?.some(m => m.id === userStore.userInfo?.id)
      )
    }

    if (sim.current_round > 0) {
      await Promise.all([
        fetchCurrentRound(simId, sim.current_round),
        loadMyDecision(simId, sim.current_round),
        fetchPreviousResults(simId)
      ])
    }
  } catch (error) {}
}

const fetchCurrentRound = async (simId, roundNum) => {
  try {
    const rounds = await simulationStore.fetchRounds(simId)
    currentRound.value = rounds.find(r => r.round_number === roundNum)
  } catch (error) {}
}

const loadMyDecision = async (simId, roundNum) => {
  if (!myTeam.value) return
  try {
    const res = await simulationStore.getMyDecision({
      team_id: myTeam.value.id,
      round: roundNum,
      simulation_id: simId
    })
    if (res && res.length > 0) {
      isSubmitted.value = true
      const dec = res[0]
      decisionForm.value = {
        standard_price: dec.standard_price,
        discount: dec.discount,
        service_investment: dec.service_investment,
        staff_training: dec.staff_training,
        advertising: dec.advertising,
        channel_expansion: dec.channel_expansion,
        room_count: dec.room_count,
        maintenance_cost: dec.maintenance_cost
      }
    } else {
      isSubmitted.value = false
    }
  } catch (error) {
    isSubmitted.value = false
  }
}

const fetchPreviousResults = async (simId) => {
  if (!myTeam.value) return
  try {
    const res = await simulationStore.getMyResults({
      team_id: myTeam.value.id,
      simulation_id: simId
    })
    previousResults.value = res.slice(-3).reverse()
  } catch (error) {}
}

const submitDecision = async () => {
  if (!decisionFormRef.value) return
  try {
    await decisionFormRef.value.validate()

    await ElMessageBox.confirm(
      `确认提交本回合决策吗？提交后将无法修改。\n预计总投入：${totalCost.value.toFixed(1)} 万元`,
      '确认提交',
      {
        confirmButtonText: '确定提交',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    submitting.value = true
    await simulationStore.submitDecision({
      simulation_id: selectedSimulation.value,
      team_id: myTeam.value.id,
      round: currentSimulation.value.current_round,
      ...decisionForm.value
    })

    isSubmitted.value = true
    ElMessage.success('决策提交成功')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('提交失败，请重试')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchSimulations()
})
</script>

<style lang="scss" scoped>
.decision-submit {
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

  .status-item {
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

  .mt-20 {
    margin-top: 20px;
  }
}
</style>
