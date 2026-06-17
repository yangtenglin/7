<template>
  <div class="not-found">
    <el-result icon="warning" title="404" sub-title="抱歉，您访问的页面不存在">
      <template #extra>
        <el-button type="primary" @click="goHome">返回首页</el-button>
      </template>
    </el-result>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { getRoleHomePage } from '@/router'

const router = useRouter()
const userStore = useUserStore()

const goHome = () => {
  if (userStore.token) {
    router.push(getRoleHomePage(userStore.userInfo?.role))
  } else {
    router.push('/login')
  }
}
</script>

<style lang="scss" scoped>
.not-found {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100vh;
  background-color: #f5f7fa;
}
</style>
