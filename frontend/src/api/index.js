import request from './request'

export const authAPI = {
  login: (data) => request.post('/auth/login/', data),
  refreshToken: (data) => request.post('/auth/refresh/', data),
  getUserInfo: () => request.get('/auth/users/me/'),
  changePassword: (data) => request.post('/auth/users/change_password/', data)
}

export const userAPI = {
  getUsers: (params) => request.get('/auth/users/', { params }),
  getTeachers: () => request.get('/auth/users/teachers/'),
  getStudents: () => request.get('/auth/users/students/')
}

export const classroomAPI = {
  getCourses: (params) => request.get('/classroom/courses/', { params }),
  getCourse: (id) => request.get(`/classroom/courses/${id}/`),
  createCourse: (data) => request.post('/classroom/courses/', data),
  updateCourse: (id, data) => request.put(`/classroom/courses/${id}/`, data),
  deleteCourse: (id) => request.delete(`/classroom/courses/${id}/`),

  getClasses: (params) => request.get('/classroom/classes/', { params }),
  getClass: (id) => request.get(`/classroom/classes/${id}/`),
  createClass: (data) => request.post('/classroom/classes/', data),
  updateClass: (id, data) => request.put(`/classroom/classes/${id}/`, data),
  deleteClass: (id) => request.delete(`/classroom/classes/${id}/`),

  enrollStudents: (classId, data) => request.post(`/classroom/classes/${classId}/enroll_students/`, data),
  getClassStudents: (classId) => request.get(`/classroom/classes/${classId}/students/`),
  getClassTeams: (classId) => request.get(`/classroom/classes/${classId}/teams/`),
  autoGroup: (classId) => request.post(`/classroom/classes/${classId}/auto_group/`),

  getTeams: (params) => request.get('/classroom/teams/', { params }),
  getTeam: (id) => request.get(`/classroom/teams/${id}/`),
  createTeam: (data) => request.post('/classroom/teams/create_team/', data),
  updateTeam: (id, data) => request.put(`/classroom/teams/${id}/`, data),
  deleteTeam: (id) => request.delete(`/classroom/teams/${id}/`),
  addTeamMembers: (teamId, data) => request.post(`/classroom/teams/${teamId}/add_members/`, data),
  removeTeamMember: (teamId, data) => request.post(`/classroom/teams/${teamId}/remove_member/`, data),

  getEnrollments: (params) => request.get('/classroom/enrollments/', { params })
}

export const simulationAPI = {
  getConfigs: (params) => request.get('/simulation/configs/', { params }),
  getConfig: (id) => request.get(`/simulation/configs/${id}/`),
  createConfig: (data) => request.post('/simulation/configs/', data),
  updateConfig: (id, data) => request.put(`/simulation/configs/${id}/`, data),
  deleteConfig: (id) => request.delete(`/simulation/configs/${id}/`),

  getSimulations: (params) => request.get('/simulation/simulations/', { params }),
  getMySimulations: () => request.get('/simulation/simulations/my_simulations/'),
  getSimulation: (id) => request.get(`/simulation/simulations/${id}/`),
  createSimulation: (data) => request.post('/simulation/simulations/', data),
  updateSimulation: (id, data) => request.put(`/simulation/simulations/${id}/`, data),
  deleteSimulation: (id) => request.delete(`/simulation/simulations/${id}/`),

  startSimulation: (id) => request.post(`/simulation/simulations/${id}/start/`),
  pauseSimulation: (id) => request.post(`/simulation/simulations/${id}/pause/`),
  resumeSimulation: (id) => request.post(`/simulation/simulations/${id}/resume/`),
  processRound: (id) => request.post(`/simulation/simulations/${id}/process_round/`),
  processAll: (id) => request.post(`/simulation/simulations/${id}/process_all/`),
  setDeadline: (id, data) => request.post(`/simulation/simulations/${id}/set_deadline/`, data),

  getRounds: (simulationId) => request.get(`/simulation/simulations/${simulationId}/rounds/`),
  getCurrentRound: (simulationId) => request.get(`/simulation/simulations/${simulationId}/current_round/`),
  getTeamStatuses: (simulationId, params) => request.get(`/simulation/simulations/${simulationId}/team_statuses/`, { params })
}

export const decisionAPI = {
  getDecisions: (params) => request.get('/decision/decisions/', { params }),
  getMyDecision: (params) => request.get('/decision/decisions/my_decision/', { params }),
  getTeamDecisions: (params) => request.get('/decision/decisions/team_decisions/', { params }),
  submitDecision: (data) => request.post('/decision/decisions/submit/', data),

  getResults: (params) => request.get('/decision/results/', { params }),
  getMyResults: (params) => request.get('/decision/results/my_results/', { params }),
  getRoundResults: (params) => request.get('/decision/results/round_results/', { params }),
  getComparison: (params) => request.get('/decision/results/comparison/', { params })
}

export const scoringAPI = {
  getScores: (params) => request.get('/scoring/scores/', { params }),
  getTeamScores: (params) => request.get('/scoring/scores/team_scores/', { params }),
  getRoundScores: (params) => request.get('/scoring/scores/round_scores/', { params }),
  getRanking: (params) => request.get('/scoring/scores/ranking/', { params }),
  addComment: (id, data) => request.post(`/scoring/scores/${id}/add_comment/`, data),

  getFinalScores: (params) => request.get('/scoring/final-scores/', { params }),
  getFinalRanking: (params) => request.get('/scoring/final-scores/final_ranking/', { params }),
  exportScores: (params) => request.get('/scoring/final-scores/export_scores/', { params }),
  addEvaluation: (id, data) => request.post(`/scoring/final-scores/${id}/add_evaluation/`, data),

  getRankingHistories: (params) => request.get('/scoring/ranking-histories/', { params }),
  getTrend: (params) => request.get('/scoring/ranking-histories/trend/', { params })
}
