<template>
  <div class="login-container admin-login">
    <div class="login-left">
      <div class="brand-section">
        <el-icon size="64" color="#fff"><Monitor /></el-icon>
        <h1>系统管理中心</h1>
        <p>Administration Center</p>
        <div class="features">
          <div class="feature-item">
            <el-icon><User /></el-icon>
            <span>用户管理</span>
          </div>
          <div class="feature-item">
            <el-icon><Setting /></el-icon>
            <span>系统配置</span>
          </div>
          <div class="feature-item">
            <el-icon><DataLine /></el-icon>
            <span>全局监控</span>
          </div>
          <div class="feature-item">
            <el-icon><Warning /></el-icon>
            <span>运维管理</span>
          </div>
        </div>
      </div>
    </div>
    <div class="login-right">
      <div class="login-box">
        <div class="login-header">
          <el-icon size="40" color="#e6a23c"><Monitor /></el-icon>
          <h2>管理员登录</h2>
          <p>系统管理入口，请使用管理员账号</p>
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
              placeholder="请输入管理员账号"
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
            type="warning"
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
          <p class="test-account">测试账号：admin / admin123</p>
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
  username: [{ required: true, message: '请输入管理员账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  try {
    await loginFormRef.value.validate()
    loading.value = true
    await userStore.login(loginForm)
    if (userStore.userInfo?.role !== 'admin') {
      ElMessage.error('请使用管理员账号登录')
      userStore.logout()
      return
    }
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch (error) {
    console.error('Login error:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.admin-login {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.login-left {
  flex: 1;
  background: linear-gradient(135deg, #5a2d0c 0%, #8b4513 50%, #a0522d 100%);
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
    background: rgba(255, 255, 255, 0.04);
    border-radius: 50%;
    top: -200px;
    right: -100px;
  }

  &::after {
    content: '';
    position: absolute;
    width: 400px;
    height: 400px;
    background: rgba(255, 255, 255, 0.06);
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
    color: #e6a23c;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 4px;
    text-decoration: none;

    &:hover {
      color: #ebb563;
    }
  }

  .test-account {
    font-size: 12px;
    color: #909399;
  }
}
</style>
