import { defineStore } from 'pinia'
import { authAPI } from '@/api'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    refreshToken: localStorage.getItem('refreshToken') || '',
    userInfo: JSON.parse(localStorage.getItem('userInfo') || 'null')
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    isTeacher: (state) => state.userInfo?.role === 'teacher' || state.userInfo?.role === 'admin',
    isStudent: (state) => state.userInfo?.role === 'student',
    isAdmin: (state) => state.userInfo?.role === 'admin'
  },

  actions: {
    async login(loginData) {
      try {
        const res = await authAPI.login(loginData)
        this.token = res.access
        this.refreshToken = res.refresh
        this.userInfo = res.user
        localStorage.setItem('token', res.access)
        localStorage.setItem('refreshToken', res.refresh)
        localStorage.setItem('userInfo', JSON.stringify(res.user))
        return res
      } catch (error) {
        throw error
      }
    },

    async getUserInfo() {
      try {
        const res = await authAPI.getUserInfo()
        this.userInfo = res
        localStorage.setItem('userInfo', JSON.stringify(res))
        return res
      } catch (error) {
        throw error
      }
    },

    async changePassword(data) {
      try {
        return await authAPI.changePassword(data)
      } catch (error) {
        throw error
      }
    },

    logout() {
      this.token = ''
      this.refreshToken = ''
      this.userInfo = null
      localStorage.removeItem('token')
      localStorage.removeItem('refreshToken')
      localStorage.removeItem('userInfo')
    }
  }
})
