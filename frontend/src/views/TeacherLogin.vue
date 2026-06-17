<template>
  <div class="login-container teacher-login">
    <div class="login-left">
      <div class="brand-section">
        <el-icon size="64" color="#fff"><School /></el-icon>
        <h1>教师管理平台</h1>
        <p>Teacher Management Portal</p>
        <div class="features">
          <div class="feature-item">
            <el-icon><Management /></el-icon>
            <span>班级管理</span>
          </div>
          <div class="feature-item">
            <el-icon><Setting /></el-icon>
            <span>模拟配置</span>
          </div>
          <div class="feature-item">
            <el-icon><Medal /></el-icon>
            <span>评分管理</span>
          </div>
          <div class="feature-item">
            <el-icon><DataAnalysis /></el-icon>
            <span>数据分析</span>
          </div>
        </div>
      </div>
    </div>
    <div class="login-right">
      <div class="login-box">
        <div class="login-header">
          <el-icon size="40" color="#409eff"><School /></el-icon>
          <h2>教师登录</h2>
          <p>欢迎回来，请登录您的教师账号</p>
        </div>
        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          class="login-form"
          @keyup.enter="handleLogin"
        >
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入教师工号"
              size="large"
              :prefix-icon="User"
            />
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              :prefix-icon="Lock"
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>
          <el-button
            type="primary"
            size="large"
            class="login-btn"
            :loading="loading"
            @click="handleLogin"
          >
            登 录
          </el-button>
        </el-form>
        <div class="login-footer">
          <router-link to="/login" class="back-link">
            <el-icon><ArrowLeft /></el-icon> 返回角色选择
          </router-link>
          <p class="test-account">测试账号：teacher1 / teacher123</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'

const router = useRouter()
const userStore = useUserStore()

const loginFormRef = ref()
const loading = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [{ required: true, message: '请输入教师工号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  try {
    await loginFormRef.value.validate()
    loading.value = true
    await userStore.login(loginForm)
    if (userStore.userInfo?.role !== 'teacher' && userStore.userInfo?.role !== 'admin') {
      ElMessage.error('请使用教师账号登录')
      userStore.logout()
      return
    }
    ElMessage.success('登录成功')
    router.push('/teacher/classes')
  } catch (error) {
    console.error('Login error:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.teacher-login {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.login-left {
  flex: 1;
  background: linear-gradient(135deg, #1e3a5f 0%, #2b6cb0 50%, #3182ce 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    width: 600px;
    height: 600px;
    background: rgba(255, 255, 255, 0.03);
    border-radius: 50%;
    top: -200px;
    right: -100px;
  }

  &::after {
    content: '';
    position: absolute;
    width: 400px;
    height: 400px;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 50%;
    bottom: -100px;
    left: -50px;
  }

  .brand-section {
    text-align: center;
    color: #fff;
    z-index: 1;

    h1 {
      margin: 20px 0 10px;
      font-size: 32px;
      font-weight: 700;
      letter-spacing: 2px;
    }

    p {
      font-size: 16px;
      opacity: 0.8;
      margin-bottom: 40px;
    }

    .features {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;

      .feature-item {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 12px 20px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        backdrop-filter: blur(10px);
        font-size: 14px;
        transition: all 0.3s;

        &:hover {
          background: rgba(255, 255, 255, 0.2);
          transform: translateY(-2px);
        }
      }
    }
  }
}

.login-right {
  width: 480px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
}

.login-box {
  width: 380px;
  padding: 0 20px;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;

  h2 {
    margin: 15px 0 5px;
    font-size: 24px;
    color: #303133;
    font-weight: 600;
  }

  p {
    margin: 0;
    color: #909399;
    font-size: 14px;
  }
}

.login-form {
  .login-btn {
    width: 100%;
    margin-top: 10px;
    font-size: 16px;
    height: 44px;
  }
}

.login-footer {
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
  display: flex;
  justify-content: space-between;
  align-items: center;

  .back-link {
    color: #409eff;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 4px;
    text-decoration: none;

    &:hover {
      color: #66b1ff;
    }
  }

  .test-account {
    font-size: 12px;
    color: #909399;
  }
}
</style>
