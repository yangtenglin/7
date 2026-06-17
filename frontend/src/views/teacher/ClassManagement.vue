<template>
  <div class="class-management">
    <div class="page-header">
      <h2>班级管理</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon> 新建班级
      </el-button>
    </div>

    <el-card v-loading="loading">
      <el-table :data="classes" @row-click="goToDetail">
        <el-table-column prop="name" label="班级名称" />
        <el-table-column prop="course_info.name" label="所属课程" />
        <el-table-column prop="semester" label="学期" />
        <el-table-column prop="student_count" label="学生人数" />
        <el-table-column prop="team_count" label="团队数量" />
        <el-table-column prop="simulation_info.name" label="模拟状态">
          <template #default="{ row }">
            <el-tag v-if="row.simulation_info" :type="statusTagType(row.simulation_info.status)" size="small">
              {{ statusText(row.simulation_info.status) }}
            </el-tag>
            <span v-else style="color: #909399">未开始</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click.stop="goToDetail(row.id)">
              详情
            </el-button>
            <el-button type="success" size="small" @click.stop="manageTeams(row)">
              分组管理
            </el-button>
            <el-button type="danger" size="small" @click.stop="deleteClass(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="createDialogVisible" title="新建班级" width="500px">
      <el-form :model="classForm" :rules="classRules" ref="classFormRef" label-width="100px">
        <el-form-item label="班级名称" prop="name">
          <el-input v-model="classForm.name" placeholder="请输入班级名称" />
        </el-form-item>
        <el-form-item label="所属课程" prop="course_id">
          <el-select v-model="classForm.course_id" placeholder="请选择课程" style="width: 100%">
            <el-option v-for="course in courses" :key="course.id" :label="course.name" :value="course.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="学期" prop="semester">
          <el-input v-model="classForm.semester" placeholder="例如：2024-2025学年第一学期" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="classForm.description" type="textarea" :rows="3" placeholder="请输入班级描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="createClass">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="teamDialogVisible" :title="`${currentClass?.name} - 分组管理`" width="800px">
      <div v-if="currentClass">
        <div class="team-header">
          <div class="team-stats">
            <el-tag>学生总数：{{ students.length }}</el-tag>
            <el-tag type="success">已分组：{{ groupedStudents }}</el-tag>
            <el-tag type="warning">未分组：{{ ungroupedStudents }}</el-tag>
          </div>
          <div class="team-actions">
            <el-button @click="enrollStudentsDialogVisible = true">
              <el-icon><UserPlus /></el-icon> 添加学生
            </el-button>
            <el-button type="primary" @click="autoGroup">
              <el-icon><MagicStick /></el-icon> 自动分组
            </el-button>
            <el-button type="success" @click="openCreateTeamDialog">
              <el-icon><Plus /></el-icon> 新建团队
            </el-button>
          </div>
        </div>

        <el-tabs v-model="activeTab">
          <el-tab-pane label="团队列表" name="teams">
            <el-table :data="teams" v-loading="teamsLoading">
              <el-table-column prop="name" label="团队名称" />
              <el-table-column label="成员">
                <template #default="{ row }">
                  <el-tag v-for="member in row.members" :key="member.id" size="small" style="margin-right: 5px">
                    {{ member.full_name }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="member_count" label="人数" width="80" />
              <el-table-column label="操作" width="200">
                <template #default="{ row }">
                  <el-button size="small" @click="addMemberToTeam(row)">
                    添加成员
                  </el-button>
                  <el-button size="small" type="danger" @click="deleteTeam(row)">
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
          <el-tab-pane label="未分组学生" name="ungrouped">
            <el-table :data="ungroupedStudentList">
              <el-table-column prop="username" label="学号" />
              <el-table-column prop="full_name" label="姓名" />
              <el-table-column label="操作" width="150">
                <template #default="{ row }">
                  <el-button size="small" type="primary" @click="assignStudent(row)">
                    分配到团队
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-dialog>

    <el-dialog v-model="enrollStudentsDialogVisible" title="添加学生" width="500px">
      <el-form label-width="80px">
        <el-form-item label="选择学生">
          <el-select
            v-model="selectedStudents"
            multiple
            filterable
            placeholder="请选择要添加的学生"
            style="width: 100%"
          >
            <el-option
              v-for="student in availableStudents"
              :key="student.id"
              :label="`${student.full_name} (${student.username})`"
              :value="student.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="enrollStudentsDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="enrolling" @click="enrollStudents">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="createTeamDialogVisible" title="新建团队" width="400px">
      <el-form :model="teamForm" :rules="teamRules" ref="teamFormRef" label-width="80px">
        <el-form-item label="团队名称" prop="name">
          <el-input v-model="teamForm.name" placeholder="请输入团队名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createTeamDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creatingTeam" @click="createTeam">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="assignDialogVisible" title="分配学生" width="400px">
      <el-form label-width="80px">
        <el-form-item label="选择团队">
          <el-select v-model="selectedTeamId" placeholder="请选择团队" style="width: 100%">
            <el-option v-for="team in teams" :key="team.id" :label="team.name" :value="team.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmAssign">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, UserPlus, MagicStick } from '@element-plus/icons-vue'
import { useClassroomStore, useSimulationStore, useUserStore } from '@/store'
import { userAPI, classroomAPI } from '@/api'

const router = useRouter()
const classroomStore = useClassroomStore()
const simulationStore = useSimulationStore()
const userStore = useUserStore()

const loading = ref(false)
const creating = ref(false)
const enrolling = ref(false)
const creatingTeam = ref(false)
const teamsLoading = ref(false)

const classes = ref([])
const courses = ref([])
const teams = ref([])
const students = ref([])
const availableStudents = ref([])

const createDialogVisible = ref(false)
const teamDialogVisible = ref(false)
const enrollStudentsDialogVisible = ref(false)
const createTeamDialogVisible = ref(false)
const assignDialogVisible = ref(false)

const classFormRef = ref()
const teamFormRef = ref()
const currentClass = ref(null)
const activeTab = ref('teams')
const selectedStudents = ref([])
const selectedTeamId = ref(null)
const selectedStudent = ref(null)

const classForm = ref({
  name: '',
  course_id: null,
  semester: '',
  description: '',
  teacher_id: null
})

const teamForm = ref({
  name: '',
  class_id: null
})

const classRules = {
  name: [{ required: true, message: '请输入班级名称', trigger: 'blur' }],
  course_id: [{ required: true, message: '请选择课程', trigger: 'change' }],
  semester: [{ required: true, message: '请输入学期', trigger: 'blur' }]
}

const teamRules = {
  name: [{ required: true, message: '请输入团队名称', trigger: 'blur' }]
}

const groupedStudents = computed(() => {
  return teams.value.reduce((sum, team) => sum + (team.members?.length || 0), 0)
})

const ungroupedStudents = computed(() => {
  return students.value.length - groupedStudents.value
})

const ungroupedStudentList = computed(() => {
  const groupedIds = new Set()
  teams.value.forEach(team => {
    team.members?.forEach(m => groupedIds.add(m.id))
  })
  return students.value.filter(s => !groupedIds.has(s.id))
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
    const [classList, courseList] = await Promise.all([
      classroomStore.fetchClasses(),
      classroomStore.fetchCourses()
    ])
    classes.value = classList
    courses.value = courseList
  } finally {
    loading.value = false
  }
}

const fetchAvailableStudents = async () => {
  try {
    const res = await userAPI.getStudents()
    availableStudents.value = res
  } catch (error) {}
}

const fetchClassDetail = async (classId) => {
  teamsLoading.value = true
  try {
    const [classDetail, classStudents, classTeams] = await Promise.all([
      classroomStore.fetchClassDetail(classId),
      classroomAPI.getClassStudents(classId),
      classroomAPI.getClassTeams(classId)
    ])
    currentClass.value = classDetail
    students.value = classStudents
    teams.value = classTeams
  } finally {
    teamsLoading.value = false
  }
}

const openCreateDialog = () => {
  classForm.value = {
    name: '',
    course_id: courses.value[0]?.id || null,
    semester: '',
    description: '',
    teacher_id: userStore.userInfo?.id
  }
  createDialogVisible.value = true
}

const createClass = async () => {
  if (!classFormRef.value) return
  try {
    await classFormRef.value.validate()
    creating.value = true
    await classroomStore.createClass(classForm.value)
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

const deleteClass = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除班级"${row.name}"吗？删除后数据将无法恢复。`,
      '确认删除',
      { type: 'warning' }
    )
    await classroomAPI.deleteClass(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const goToDetail = (row) => {
  const id = typeof row === 'object' ? row.id : row
  router.push(`/teacher/class/${id}`)
}

const manageTeams = async (row) => {
  currentClass.value = row
  teamDialogVisible.value = true
  await fetchClassDetail(row.id)
  await fetchAvailableStudents()
}

const openCreateTeamDialog = () => {
  teamForm.value = {
    name: '',
    class_id: currentClass.value?.id
  }
  createTeamDialogVisible.value = true
}

const createTeam = async () => {
  if (!teamFormRef.value) return
  try {
    await teamFormRef.value.validate()
    creatingTeam.value = true
    await classroomStore.createTeam(teamForm.value)
    ElMessage.success('创建成功')
    createTeamDialogVisible.value = false
    fetchClassDetail(currentClass.value.id)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('创建失败')
    }
  } finally {
    creatingTeam.value = false
  }
}

const deleteTeam = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除团队"${row.name}"吗？`,
      '确认删除',
      { type: 'warning' }
    )
    await classroomAPI.deleteTeam(row.id)
    ElMessage.success('删除成功')
    fetchClassDetail(currentClass.value.id)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const enrollStudents = async () => {
  if (!selectedStudents.value.length) {
    ElMessage.warning('请选择学生')
    return
  }
  try {
    enrolling.value = true
    await classroomStore.enrollStudents(currentClass.value.id, selectedStudents.value)
    ElMessage.success('添加成功')
    enrollStudentsDialogVisible.value = false
    selectedStudents.value = []
    fetchClassDetail(currentClass.value.id)
  } catch (error) {
    ElMessage.error('添加失败')
  } finally {
    enrolling.value = false
  }
}

const autoGroup = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要自动分组吗？系统会将未分组的学生平均分配到各团队。',
      '确认自动分组',
      { type: 'warning' }
    )
    await classroomStore.autoGroup(currentClass.value.id)
    ElMessage.success('分组成功')
    fetchClassDetail(currentClass.value.id)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('分组失败')
    }
  }
}

const assignStudent = (student) => {
  selectedStudent.value = student
  selectedTeamId.value = null
  assignDialogVisible.value = true
}

const addMemberToTeam = (team) => {
  selectedTeamId.value = team.id
  selectedStudent.value = null
  assignDialogVisible.value = true
}

const confirmAssign = async () => {
  if (!selectedTeamId.value) {
    ElMessage.warning('请选择团队')
    return
  }

  try {
    if (selectedStudent.value) {
      await classroomAPI.addTeamMembers(selectedTeamId.value, {
        student_ids: [selectedStudent.value.id]
      })
    }
    ElMessage.success('分配成功')
    assignDialogVisible.value = false
    selectedStudent.value = null
    selectedTeamId.value = null
    fetchClassDetail(currentClass.value.id)
  } catch (error) {
    ElMessage.error('分配失败')
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
.class-management {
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

  .team-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;

    .team-stats {
      :deep(.el-tag) {
        margin-right: 10px;
      }
    }

    .team-actions {
      :deep(.el-button) {
        margin-left: 10px;
      }
    }
  }
}
</style>
