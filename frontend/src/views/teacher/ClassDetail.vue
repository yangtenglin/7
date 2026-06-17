<template>
  <div class="class-detail" v-loading="loading">
    <div class="page-header">
      <h2>{{ classInfo?.name || '班级详情' }}</h2>
      <el-button @click="goBack">返回列表</el-button>
    </div>

    <el-row :gutter="20" v-if="classInfo">
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>基本信息</span>
          </template>
          <div class="info-item">
            <span class="label">所属课程：</span>
            <span class="value">{{ classInfo.course_info?.name }}</span>
          </div>
          <div class="info-item">
            <span class="label">学期：</span>
            <span class="value">{{ classInfo.semester }}</span>
          </div>
          <div class="info-item">
            <span class="label">学生人数：</span>
            <span class="value">{{ classInfo.student_count }} 人</span>
          </div>
          <div class="info-item">
            <span class="label">团队数量：</span>
            <span class="value">{{ classInfo.team_count }} 支</span>
          </div>
          <div class="info-item">
            <span class="label">授课教师：</span>
            <span class="value">{{ classInfo.teacher_info?.full_name }}</span>
          </div>
          <div class="info-item" v-if="classInfo.description">
            <span class="label">班级描述：</span>
            <span class="value">{{ classInfo.description }}</span>
          </div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card v-if="classInfo.simulation_info">
          <template #header>
            <span>模拟状态</span>
            <el-tag :type="statusTagType(classInfo.simulation_info.status)" style="margin-left: 10px">
              {{ statusText(classInfo.simulation_info.status) }}
            </el-tag>
          </template>
          <div class="simulation-info">
            <div class="info-item">
              <span class="label">模拟名称：</span>
              <span class="value">{{ classInfo.simulation_info.name }}</span>
            </div>
            <div class="info-item">
              <span class="label">当前进度：</span>
              <span class="value">
                第 {{ classInfo.simulation_info.current_round }} / {{ classInfo.simulation_info.config?.total_rounds }} 回合
              </span>
            </div>
            <el-progress
              :percentage="Math.round(classInfo.simulation_info.current_round / classInfo.simulation_info.config?.total_rounds * 100)"
              style="margin: 20px 0"
            />
            <div class="simulation-actions">
              <el-button type="primary" @click="goToSimulation">查看模拟详情</el-button>
            </div>
          </div>
        </el-card>
        <el-card v-else>
          <template #header>
            <span>模拟状态</span>
          </template>
          <el-empty description="暂无模拟，请到模拟管理创建">
            <el-button type="primary" @click="goToCreateSimulation">创建模拟</el-button>
          </el-empty>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>学生列表</span>
          </template>
          <el-table :data="students" size="small">
            <el-table-column prop="username" label="学号" width="120" />
            <el-table-column prop="full_name" label="姓名" width="120" />
            <el-table-column prop="team_info.name" label="所属团队">
              <template #default="{ row }">
                <el-tag v-if="row.team_info" size="small">{{ row.team_info.name }}</el-tag>
                <span v-else style="color: #e6a23c">未分组</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>团队列表</span>
          </template>
          <el-table :data="teams" size="small">
            <el-table-column prop="name" label="团队名称" width="150" />
            <el-table-column label="成员">
              <template #default="{ row }">
                <el-tag
                  v-for="member in row.members"
                  :key="member.id"
                  size="small"
                  style="margin-right: 5px; margin-bottom: 5px"
                >
                  {{ member.full_name }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="member_count" label="人数" width="80" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20" v-if="classInfo.simulation_info">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>各团队经营数据</span>
            <el-select v-model="selectedRound" placeholder="选择回合" style="width: 150px" @change="onRoundChange">
              <el-option v-for="round in availableRounds" :key="round" :label="`第${round}回合`" :value="round" />
            </el-select>
          </template>
          <el-table :data="roundResults" size="small" v-loading="resultsLoading">
            <el-table-column prop="team_info.name" label="团队" width="150" />
            <el-table-column prop="total_revenue" label="总收入(万元)" sortable />
            <el-table-column prop="total_cost" label="总成本(万元)" sortable />
            <el-table-column prop="net_profit" label="净利润(万元)" sortable>
              <template #default="{ row }">
                <span :class="{ 'text-danger': row.net_profit < 0 }">{{ row.net_profit }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="market_share" label="市场份额(%)" sortable />
            <el-table-column prop="occupancy_rate" label="入住率(%)" sortable />
            <el-table-column prop="customer_satisfaction" label="满意度" sortable />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useClassroomStore, useSimulationStore } from '@/store'
import { classroomAPI, decisionAPI } from '@/api'

const route = useRoute()
const router = useRouter()
const classroomStore = useClassroomStore()
const simulationStore = useSimulationStore()

const loading = ref(false)
const resultsLoading = ref(false)
const classInfo = ref(null)
const students = ref([])
const teams = ref([])
const roundResults = ref([])
const selectedRound = ref(null)

const classId = computed(() => route.params.id)

const availableRounds = computed(() => {
  const sim = classInfo.value?.simulation_info
  if (!sim) return []
  const rounds = []
  for (let i = 1; i < sim.current_round; i++) {
    rounds.push(i)
  }
  return rounds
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

const fetchData = async () => {
  loading.value = true
  try {
    const [cls, classStudents, classTeams] = await Promise.all([
      classroomStore.fetchClassDetail(classId.value),
      classroomAPI.getClassStudents(classId.value),
      classroomAPI.getClassTeams(classId.value)
    ])
    classInfo.value = cls
    students.value = classStudents
    teams.value = classTeams

    if (cls.simulation_info && cls.simulation_info.current_round > 1) {
      selectedRound.value = cls.simulation_info.current_round - 1
      fetchRoundResults()
    }
  } finally {
    loading.value = false
  }
}

const fetchRoundResults = async () => {
  if (!selectedRound.value || !classInfo.value?.simulation_info) return
  resultsLoading.value = true
  try {
    const res = await decisionAPI.getRoundResults({
      round_id: selectedRound.value,
      simulation_id: classInfo.value.simulation_info.id
    })
    roundResults.value = res
  } finally {
    resultsLoading.value = false
  }
}

const onRoundChange = () => {
  fetchRoundResults()
}

const goBack = () => {
  router.push('/teacher/classes')
}

const goToSimulation = () => {
  router.push('/teacher/simulations')
}

const goToCreateSimulation = () => {
  router.push('/teacher/simulations')
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
.class-detail {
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

  .simulation-info {
    .simulation-actions {
      display: flex;
      justify-content: flex-end;
    }
  }

  .mt-20 {
    margin-top: 20px;
  }
}
</style>
