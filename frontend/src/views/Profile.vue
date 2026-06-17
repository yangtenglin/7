<template>
  <div class="profile-container">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card class="user-card">
          <div class="avatar-section">
            <el-avatar :size="120" :src="userStore.userInfo?.avatar">
              {{ userStore.userInfo?.full_name?.charAt(0) || userStore.userInfo?.username?.charAt(0) }}
            </el-avatar>
            <h2>{{ userStore.userInfo?.full_name || userStore.userInfo?.username }}</h2>
            <el-tag :type="roleTagType" size="large">
              {{ userStore.userInfo?.role_display }}
            </el-tag>
          </div>
          <el-descriptions :column="1" border size="small" class="user-info">
            <el-descriptions-item label="用户名">
              {{ userStore.userInfo?.username }}
            </el-descriptions-item>
            <el-descriptions-item label="邮箱">
              {{ userStore.userInfo?.email }}
            </el-descriptions-item>
            <el-descriptions-item label="电话">
              {{ userStore.userInfo?.phone || '未设置' }}
            </el-descriptions-item>
            <el-descriptions-item label="学号/工号">
              {{ userStore.userInfo?.student_id || '未设置' }}
            </el-descriptions-item>
            <el-descriptions-item label="部门">
              {{ userStore.userInfo?.department || '未设置' }}
            </el-descriptions-item>
            <el-descriptions-item label="注册时间">
              {{ formatDate(userStore.userInfo?.date_joined) }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>我的团队</span>
            </div>
          </template>
          <el-table :data="teams" v-loading="teamsLoading">
            <el-table-column prop="name" label="团队名称" />
            <el-table-column prop="class_info.name" label="所属班级" />
            <el-table-column prop="slogan" label="团队口号" />
            <el-table-column prop="member_count" label="成员数" width="100" />
            <el-table-column label="操作" width="150">
              <template #default="{ row }">
                <el-button type="primary" size="small" link @click="viewTeam(row)">
                  查看详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
        <el-card class="mt-20">
          <template #header>
            <div class="card-header">
              <span>参与的模拟</span>
            </div>
          </template>
          <el-table :data="simulations" v-loading="simulationsLoading">
            <el-table-column prop="name" label="模拟名称" />
            <el-table-column prop="class_obj_info.name" label="所属班级" />
            <el-table-column prop="status_display" label="状态">
              <template #default="{ row }">
                <el-tag :type="statusTagType(row.status)">
                  {{ row.status_display }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="当前回合">
              <template #default="{ row }">
                {{ row.current_round }} / {{ row.config_info?.total_rounds }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150">
              <template #default="{ row }">
                <el-button type="primary" size="small" link @click="viewSimulation(row)">
                  进入模拟
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import dayjs from 'dayjs'
import { useUserStore, useClassroomStore, useSimulationStore } from '@/store'

const router = useRouter()
const userStore = useUserStore()
const classroomStore = useClassroomStore()
const simulationStore = useSimulationStore()

const teams = ref([])
const teamsLoading = ref(false)
const simulations = ref([])
const simulationsLoading = ref(false)

const roleTagType = computed(() => {
  const role = userStore.userInfo?.role
  if (role === 'admin') return 'danger'
  if (role === 'teacher') return 'primary'
  return 'success'
})

const statusTagType = (status) => {
  const types = {
    draft: 'info',
    in_progress: 'success',
    paused: 'warning',
    completed: 'primary'
  }
  return types[status] || 'info'
}

const formatDate = (date) => {
  return date ? dayjs(date).format('YYYY-MM-DD HH:mm') : '-'
}

const fetchTeams = async () => {
  teamsLoading.value = true
  try {
    const res = await classroomStore.fetchTeams()
    teams.value = res
  } finally {
    teamsLoading.value = false
  }
}

const fetchSimulations = async () => {
  simulationsLoading.value = true
  try {
    const res = await simulationStore.fetchMySimulations()
    simulations.value = res
  } finally {
    simulationsLoading.value = false
  }
}

const viewTeam = (team) => {
  router.push(`/simulation/${team.id}`)
}

const viewSimulation = (simulation) => {
  router.push(`/simulation/${simulation.id}`)
}

onMounted(() => {
  fetchTeams()
  fetchSimulations()
})
</script>

<style lang="scss" scoped>
.profile-container {
  .user-card {
    .avatar-section {
      text-align: center;
      padding: 20px 0 30px 0;
      border-bottom: 1px solid #ebeef5;
      margin-bottom: 20px;

      h2 {
        margin: 15px 0 10px 0;
        font-size: 20px;
        color: #303133;
      }
    }
  }

  .card-header {
    font-weight: 500;
    font-size: 16px;
  }
}
</style>
