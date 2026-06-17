<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <el-icon size="56" color="#409eff"><Hotel /></el-icon>
        <h1>酒店模拟经营教学平台</h1>
        <p>Hotel Simulation Teaching Platform</p>
      </div>
      <div class="role-section">
        <p class="role-title">请选择您的身份</p>
        <div class="role-cards">
          <div class="role-card teacher-card" @click="goToLogin('teacher')">
            <div class="role-icon">
              <el-icon size="40" color="#fff"><School /></el-icon>
            </div>
            <h3>教师登录</h3>
            <p>管理班级、配置模拟、评分管理</p>
            <div class="role-arrow">
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
          <div class="role-card student-card" @click="goToLogin('student')">
            <div class="role-icon">
              <el-icon size="40" color="#fff"><Reading /></el-icon>
            </div>
            <h3>学生登录</h3>
            <p>参与模拟经营、提交决策、查看排名</p>
            <div class="role-arrow">
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
          <div class="role-card admin-card" @click="goToLogin('admin')">
            <div class="role-icon">
              <el-icon size="40" color="#fff"><Monitor /></el-icon>
            </div>
            <h3>管理员登录</h3>
            <p>系统管理、用户管理、全局监控</p>
            <div class="role-arrow">
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const goToLogin = (role) => {
  router.push(`/login/${role}`)
}
</script>

<style lang="scss" scoped>
.login-container {
  width: 100%;
  height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-box {
  width: 900px;
  padding: 50px 40px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
}

.login-header {
  text-align: center;
  margin-bottom: 40px;

  h1 {
    margin: 15px 0 5px 0;
    font-size: 28px;
    color: #303133;
    font-weight: 700;
    letter-spacing: 2px;
  }

  p {
    margin: 0;
    color: #909399;
    font-size: 14px;
  }
}

.role-section {
  .role-title {
    text-align: center;
    font-size: 16px;
    color: #606266;
    margin-bottom: 30px;
  }
}

.role-cards {
  display: flex;
  gap: 24px;
  justify-content: center;
}

.role-card {
  flex: 1;
  padding: 30px 24px;
  border-radius: 12px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  border: 2px solid transparent;

  &:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.12);
  }

  .role-icon {
    width: 72px;
    height: 72px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 16px;
  }

  h3 {
    font-size: 20px;
    font-weight: 600;
    margin-bottom: 8px;
  }

  p {
    font-size: 13px;
    color: #909399;
    line-height: 1.5;
  }

  .role-arrow {
    margin-top: 16px;
    font-size: 20px;
    transition: transform 0.3s;
  }

  &:hover .role-arrow {
    transform: translateX(4px);
  }

  &.teacher-card {
    background: #ecf5ff;
    border-color: #d9ecff;

    .role-icon {
      background: linear-gradient(135deg, #409eff, #2b6cb0);
    }

    h3 {
      color: #2b6cb0;
    }

    .role-arrow {
      color: #409eff;
    }

    &:hover {
      border-color: #409eff;
    }
  }

  &.student-card {
    background: #f0f9eb;
    border-color: #e1f3d8;

    .role-icon {
      background: linear-gradient(135deg, #67c23a, #38a169);
    }

    h3 {
      color: #38a169;
    }

    .role-arrow {
      color: #67c23a;
    }

    &:hover {
      border-color: #67c23a;
    }
  }

  &.admin-card {
    background: #fdf6ec;
    border-color: #faecd8;

    .role-icon {
      background: linear-gradient(135deg, #e6a23c, #a0522d);
    }

    h3 {
      color: #a0522d;
    }

    .role-arrow {
      color: #e6a23c;
    }

    &:hover {
      border-color: #e6a23c;
    }
  }
}
</style>
