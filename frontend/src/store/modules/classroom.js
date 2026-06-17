import { defineStore } from 'pinia'
import { classroomAPI } from '@/api'

export const useClassroomStore = defineStore('classroom', {
  state: () => ({
    courses: [],
    classes: [],
    teams: [],
    currentClass: null,
    currentTeam: null
  }),

  actions: {
    async fetchCourses(params) {
      const res = await classroomAPI.getCourses(params)
      this.courses = res.results || res
      return res
    },

    async fetchClasses(params) {
      const res = await classroomAPI.getClasses(params)
      this.classes = res.results || res
      return res
    },

    async fetchTeams(params) {
      const res = await classroomAPI.getTeams(params)
      this.teams = res.results || res
      return res
    },

    async fetchClassDetail(id) {
      const res = await classroomAPI.getClass(id)
      this.currentClass = res
      return res
    },

    async fetchTeamDetail(id) {
      const res = await classroomAPI.getTeam(id)
      this.currentTeam = res
      return res
    },

    async createCourse(data) {
      return await classroomAPI.createCourse(data)
    },

    async createClass(data) {
      return await classroomAPI.createClass(data)
    },

    async createTeam(data) {
      return await classroomAPI.createTeam(data)
    },

    async enrollStudents(classId, studentIds) {
      return await classroomAPI.enrollStudents(classId, {
        class_id: classId,
        student_ids: studentIds
      })
    },

    async autoGroup(classId) {
      return await classroomAPI.autoGroup(classId)
    }
  }
})
