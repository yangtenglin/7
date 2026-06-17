<template>
  <div class="simulation-management">
    <div class="page-header">
      <h2>模拟管理</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon> 新建模拟
      </el-button>
    </div>

    <el-card v-loading="loading">
      <el-table :data="simulations">
        <el-table-column prop="name" label="模拟名称" />
        <el-table-column prop="class_info.name" label="所属班级" />
        <el-table-column prop="config.name" label="配置模板" />
        <el-table-column prop="current_round" label="进度">
          <template #default="{ row }">
            第 {{ row.current_round }} / {{ row.config?.total_rounds }} 回合
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small">
              {{ statusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="decision_deadline" label="截止时间" width="180">
          <template #default="{ row }">
            {{ row.decision_deadline ? formatDate(row.decision_deadline) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="320">
          <template #default="{ row }">
            <el-button v-if="row.status === 'draft'" type="success" size="small" @click="startSimulation(row)">
              开始
            </el-button>
            <el-button v-if="row.status === 'in_progress'" type="warning" size="small" @click="processRound(row)">
              结算回合
            </el-button>
            <el-button v-if="row.status === 'in_progress'" type="primary" size="small" @click="setDeadline(row)">
              设置截止
            </el-button>
            <el-button v-if="row.status === 'in_progress'" type="info" size="small" @click="processAll(row)">
              一键结束
            </el-button>
            <el-button type="danger" size="small" @click="deleteSimulation(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="createDialogVisible" title="新建模拟" width="500px">
      <el-form :model="simulationForm" :rules="simulationRules" ref="simulationFormRef" label-width="100px">
        <el-form-item label="模拟名称" prop="name">
          <el-input v-model="simulationForm.name" placeholder="请输入模拟名称" />
        </el-form-item>
        <el-form-item label="所属班级" prop="class_id">
          <el-select v-model="simulationForm.class_id" placeholder="请选择班级" style="width: 100%">
            <el-option v-for="cls in classes" :key="cls.id" :label="cls.name" :value="cls.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="配置模板" prop="config_id">
          <el-select v-model="simulationForm.config_id" placeholder="请选择配置模板" style="width: 100%">
            <el-option v-for="config in configs" :key="config.id" :label="config.name" :value="config.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="模拟说明" prop="description">
          <el-input v-model="simulationForm.description" type="textarea" :rows="3" placeholder="请输入模拟说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="createSimulation">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="deadlineDialogVisible" title="设置决策截止时间" width="400px">
      <el-form label-width="100px">
        <el-form-item label="截止时间">
          <el-date-picker
            v-model="deadlineDate"
            type="datetime"
            placeholder="选择截止时间"
            style="width: 100%"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DD HH:mm:ss"
          />
        </el-form-item>
        <el-form-item label="或设置">
          <el-radio-group v-model="deadlineQuick">
            <el-radio-button :value="1">1小时</el-radio-button>
            <el-radio-button :value="6">6小时</el-radio-button>
            <el-radio-button :value="12">12小时</el-radio-button>
            <el-radio-button :value="24">24小时</el-radio-button>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="deadlineDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="settingDeadline" @click="confirmSetDeadline">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useSimulationStore, useClassroomStore } from '@/store'
import { simulationAPI } from '@/api'
import dayjs from 'dayjs'

const simulationStore = useSimulationStore()
const classroomStore = useClassroomStore()

const loading = ref(false)
const creating = ref(false)
const settingDeadline = ref(false)

const simulations = ref([])
const classes = ref([])
const configs = ref([])

const createDialogVisible = ref(false)
const deadlineDialogVisible = ref(false)
const simulationFormRef = ref()
const currentSimulation = ref(null)
const deadlineDate = ref(null)
const deadlineQuick = ref(null)

const simulationForm = ref({
  name: '',
  class_id: null,
  config_id: null,
  description: ''
})

const simulationRules = {
  name: [{ required: true, message: '请输入模拟名称', trigger: 'blur' }],
  class_id: [{ required: true, message: '请选择班级', trigger: 'change' }],
  config_id: [{ required: true, message: '请选择配置模板', trigger: 'change' }]
}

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
    const [simList, classList, configList] = await Promise.all([
      simulationStore.fetchSimulations(),
      classroomStore.fetchClasses(),
      simulationStore.fetchConfigs()
    ])
    simulations.value = simList
    classes.value = classList
    configs.value = configList
  } finally {
    loading.value = false
  }
}

const openCreateDialog = () => {
  simulationForm.value = {
    name: '',
    class_id: classes.value[0]?.id || null,
    config_id: configs.value[0]?.id || null,
    description: ''
  }
  createDialogVisible.value = true
}

const createSimulation = async () => {
  if (!simulationFormRef.value) return
  try {
    await simulationFormRef.value.validate()
    creating.value = true
    await simulationStore.createSimulation(simulationForm.value)
    ElMessage.success('创建成功')
    createDialogVisible.value = false
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('创建失败')
    }
  } finally {
    creating.value = false
  }
}

const startSimulation = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要开始模拟"${row.name}"吗？开始后将进入第1回合。`,
      '确认开始',
      { type: 'warning' }
    )
    await simulationStore.startSimulation(row.id)
    ElMessage.success('模拟已开始')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const processRound = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要结算第${row.current_round}回合吗？结算后学生将无法修改本回合决策。`,
      '确认结算',
      { type: 'warning' }
    )
    await simulationStore.processRound(row.id)
    ElMessage.success('回合结算完成')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('结算失败')
    }
  }
}

const processAll = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要一键结束模拟吗？系统将自动结算剩余所有回合。`,
      '确认结束',
      { type: 'warning' }
    )
    await simulationStore.processAll(row.id)
    ElMessage.success('模拟已结束')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const setDeadline = (row) => {
  currentSimulation.value = row
  deadlineDate.value = null
  deadlineQuick.value = null
  deadlineDialogVisible.value = true
}

const confirmSetDeadline = async () => {
  if (!deadlineDate.value && !deadlineQuick.value) {
    ElMessage.warning('请选择截止时间')
    return
  }

  try {
    settingDeadline.value = true
    let hours = deadlineQuick.value
    if (deadlineDate.value) {
      hours = dayjs(deadlineDate.value).diff(dayjs(), 'hour')
    }
    await simulationStore.setDeadline(currentSimulation.value.id, hours)
    ElMessage.success('截止时间已设置')
    deadlineDialogVisible.value = false
    fetchData()
  } catch (error) {
    ElMessage.error('设置失败')
  } finally {
    settingDeadline.value = false
  }
}

const deleteSimulation = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除模拟"${row.name}"吗？删除后数据将无法恢复。`,
      '确认删除',
      { type: 'warning' }
    )
    await simulationAPI.deleteSimulation(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
.simulation-management {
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
