<template>
  <div class="config-management">
    <div class="page-header">
      <h2>参数配置</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon> 新建配置
      </el-button>
    </div>

    <el-card v-loading="loading">
      <el-table :data="configs">
        <el-table-column prop="name" label="配置名称" />
        <el-table-column prop="total_rounds" label="总回合数" width="100" />
        <el-table-column prop="initial_market_size" label="初始市场规模" width="120" />
        <el-table-column prop="market_growth_rate" label="市场增长率(%)" width="120" />
        <el-table-column prop="price_elasticity" label="价格弹性" width="100" />
        <el-table-column prop="ad_elasticity" label="广告弹性" width="100" />
        <el-table-column prop="is_default" label="默认配置" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.is_default" type="success" size="small">是</el-tag>
            <span v-else style="color: #909399">否</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="editConfig(row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" @click="deleteConfig(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="createDialogVisible" :title="isEdit ? '编辑配置' : '新建配置'" width="600px">
      <el-form :model="configForm" :rules="configRules" ref="configFormRef" label-width="140px">
        <el-form-item label="配置名称" prop="name">
          <el-input v-model="configForm.name" placeholder="请输入配置名称" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="configForm.description" type="textarea" :rows="2" placeholder="请输入配置描述" />
        </el-form-item>
        <el-divider content-position="left">市场参数</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="总回合数" prop="total_rounds">
              <el-input-number v-model="configForm.total_rounds" :min="1" :max="20" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="初始市场规模" prop="initial_market_size">
              <el-input-number v-model="configForm.initial_market_size" :min="1000" :max="50000" :step="100" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="市场增长率(%)" prop="market_growth_rate">
              <el-input-number v-model="configForm.market_growth_rate" :min="0" :max="50" :step="0.5" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="价格弹性" prop="price_elasticity">
              <el-input-number v-model="configForm.price_elasticity" :min="0.1" :max="5" :step="0.1" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="广告弹性" prop="ad_elasticity">
              <el-input-number v-model="configForm.ad_elasticity" :min="0.1" :max="3" :step="0.1" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="服务质量弹性" prop="service_elasticity">
              <el-input-number v-model="configForm.service_elasticity" :min="0.1" :max="3" :step="0.1" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-divider content-position="left">成本参数</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="单位变动成本(元)" prop="variable_cost_per_room">
              <el-input-number v-model="configForm.variable_cost_per_room" :min="10" :max="500" :step="10" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="固定成本(万元)" prop="fixed_cost">
              <el-input-number v-model="configForm.fixed_cost" :min="1" :max="500" :step="1" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-divider content-position="left">评分权重</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="利润权重(%)" prop="profit_weight">
              <el-input-number v-model="configForm.profit_weight" :min="0" :max="100" :step="5" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="市场份额权重(%)" prop="market_share_weight">
              <el-input-number v-model="configForm.market_share_weight" :min="0" :max="100" :step="5" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="满意度权重(%)" prop="satisfaction_weight">
              <el-input-number v-model="configForm.satisfaction_weight" :min="0" :max="100" :step="5" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="设为默认配置">
          <el-switch v-model="configForm.is_default" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveConfig">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useSimulationStore } from '@/store'
import { simulationAPI } from '@/api'

const simulationStore = useSimulationStore()

const loading = ref(false)
const saving = ref(false)
const isEdit = ref(false)
const configs = ref([])
const createDialogVisible = ref(false)
const configFormRef = ref()
const currentConfigId = ref(null)

const defaultConfig = {
  name: '',
  description: '',
  total_rounds: 8,
  initial_market_size: 10000,
  market_growth_rate: 5,
  price_elasticity: 1.5,
  ad_elasticity: 0.8,
  service_elasticity: 0.6,
  variable_cost_per_room: 100,
  fixed_cost: 50,
  profit_weight: 40,
  market_share_weight: 30,
  satisfaction_weight: 30,
  is_default: false
}

const configForm = ref({ ...defaultConfig })

const configRules = {
  name: [{ required: true, message: '请输入配置名称', trigger: 'blur' }],
  total_rounds: [{ required: true, message: '请输入总回合数', trigger: 'blur' }],
  initial_market_size: [{ required: true, message: '请输入初始市场规模', trigger: 'blur' }],
  price_elasticity: [{ required: true, message: '请输入价格弹性', trigger: 'blur' }],
  ad_elasticity: [{ required: true, message: '请输入广告弹性', trigger: 'blur' }],
  service_elasticity: [{ required: true, message: '请输入服务质量弹性', trigger: 'blur' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await simulationStore.fetchConfigs()
    configs.value = res
  } finally {
    loading.value = false
  }
}

const openCreateDialog = () => {
  isEdit.value = false
  currentConfigId.value = null
  configForm.value = { ...defaultConfig }
  createDialogVisible.value = true
}

const editConfig = (row) => {
  isEdit.value = true
  currentConfigId.value = row.id
  configForm.value = { ...row }
  createDialogVisible.value = true
}

const saveConfig = async () => {
  if (!configFormRef.value) return
  try {
    await configFormRef.value.validate()

    const totalWeight = parseFloat(configForm.value.profit_weight) +
      parseFloat(configForm.value.market_share_weight) +
      parseFloat(configForm.value.satisfaction_weight)
    if (totalWeight !== 100) {
      ElMessage.warning('利润、市场份额、满意度权重之和必须等于100%')
      return
    }

    saving.value = true
    if (isEdit.value) {
      await simulationAPI.updateConfig(currentConfigId.value, configForm.value)
      ElMessage.success('更新成功')
    } else {
      await simulationStore.createConfig(configForm.value)
      ElMessage.success('创建成功')
    }
    createDialogVisible.value = false
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('保存失败')
    }
  } finally {
    saving.value = false
  }
}

const deleteConfig = async (row) => {
  if (row.is_default) {
    ElMessage.warning('默认配置不能删除')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定要删除配置"${row.name}"吗？`,
      '确认删除',
      { type: 'warning' }
    )
    await simulationAPI.deleteConfig(row.id)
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
.config-management {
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
