import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/modules/user'
import NProgress from 'nprogress'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '选择身份', requiresAuth: false }
  },
  {
    path: '/login/teacher',
    name: 'TeacherLogin',
    component: () => import('@/views/TeacherLogin.vue'),
    meta: { title: '教师登录', requiresAuth: false }
  },
  {
    path: '/login/student',
    name: 'StudentLogin',
    component: () => import('@/views/StudentLogin.vue'),
    meta: { title: '学生登录', requiresAuth: false }
  },
  {
    path: '/login/admin',
    name: 'AdminLogin',
    component: () => import('@/views/AdminLogin.vue'),
    meta: { title: '管理员登录', requiresAuth: false }
  },
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/',
    component: () => import('@/components/Layout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '数据看板', icon: 'DataAnalysis', roles: ['student', 'admin'] }
      },
      {
        path: 'simulations',
        name: 'Simulations',
        component: () => import('@/views/SimulationList.vue'),
        meta: { title: '模拟经营', icon: 'Management', roles: ['student', 'admin'] }
      },
      {
        path: 'simulation/:id',
        name: 'SimulationDetail',
        component: () => import('@/views/SimulationDetail.vue'),
        meta: { title: '模拟详情', icon: 'Management', roles: ['student', 'admin'], hidden: true }
      },
      {
        path: 'decision',
        name: 'Decision',
        component: () => import('@/views/DecisionSubmit.vue'),
        meta: { title: '决策提交', icon: 'Edit', roles: ['student', 'admin'] }
      },
      {
        path: 'ranking',
        name: 'Ranking',
        component: () => import('@/views/Ranking.vue'),
        meta: { title: '评分排名', icon: 'Trophy', roles: ['student', 'admin'] }
      },
      {
        path: 'teacher/classes',
        name: 'TeacherClasses',
        component: () => import('@/views/teacher/ClassManagement.vue'),
        meta: { title: '班级管理', icon: 'School', roles: ['teacher', 'admin'] }
      },
      {
        path: 'teacher/class/:id',
        name: 'TeacherClassDetail',
        component: () => import('@/views/teacher/ClassDetail.vue'),
        meta: { title: '班级详情', icon: 'School', roles: ['teacher', 'admin'], hidden: true }
      },
      {
        path: 'teacher/simulations',
        name: 'TeacherSimulations',
        component: () => import('@/views/teacher/SimulationManagement.vue'),
        meta: { title: '模拟管理', icon: 'Setting', roles: ['teacher', 'admin'] }
      },
      {
        path: 'teacher/scoring',
        name: 'TeacherScoring',
        component: () => import('@/views/teacher/ScoringManagement.vue'),
        meta: { title: '评分管理', icon: 'Medal', roles: ['teacher', 'admin'] }
      },
      {
        path: 'teacher/configs',
        name: 'TeacherConfigs',
        component: () => import('@/views/teacher/ConfigManagement.vue'),
        meta: { title: '参数配置', icon: 'Tools', roles: ['teacher', 'admin'] }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人中心', icon: 'User', hidden: true }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/404.vue'),
    meta: { title: '页面不存在', requiresAuth: false }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

const getRoleHomePage = (role) => {
  if (role === 'teacher') return '/teacher/classes'
  if (role === 'student') return '/dashboard'
  if (role === 'admin') return '/dashboard'
  return '/dashboard'
}

const getRoleLoginPage = (role) => {
  if (role === 'teacher') return '/login/teacher'
  if (role === 'student') return '/login/student'
  if (role === 'admin') return '/login/admin'
  return '/login'
}

router.beforeEach(async (to, from, next) => {
  NProgress.start()
  document.title = `${to.meta.title || ''} - ${import.meta.env.VITE_APP_TITLE}`

  const userStore = useUserStore()
  const requiresAuth = to.meta.requiresAuth !== false

  if (requiresAuth) {
    if (!userStore.token) {
      next({ path: '/login', query: { redirect: to.fullPath } })
      return
    }

    if (to.meta.roles && to.meta.roles.length > 0) {
      const hasRole = to.meta.roles.includes(userStore.userInfo?.role)
      if (!hasRole) {
        next(getRoleHomePage(userStore.userInfo?.role))
        return
      }
    }
  } else {
    if (userStore.token && to.path.startsWith('/login')) {
      next(getRoleHomePage(userStore.userInfo?.role))
      return
    }
  }

  next()
})

router.afterEach(() => {
  NProgress.done()
})

export default router
export { getRoleHomePage, getRoleLoginPage }
