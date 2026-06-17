import { defineStore } from 'pinia'
import { simulationAPI, decisionAPI, scoringAPI } from '@/api'

export const useSimulationStore = defineStore('simulation', {
  state: () => ({
    simulations: [],
    currentSimulation: null,
    currentRound: null,
    rounds: [],
    teamStatuses: [],
    configs: [],
    results: [],
    scores: [],
    finalScores: [],
    rankingTrend: []
  }),

  actions: {
    async fetchMySimulations() {
      const res = await simulationAPI.getMySimulations()
      this.simulations = res.results || res
      return res
    },

    async fetchSimulations(params) {
      const res = await simulationAPI.getSimulations(params)
      this.simulations = res.results || res
      return res
    },

    async fetchSimulationDetail(id) {
      const res = await simulationAPI.getSimulation(id)
      this.currentSimulation = res
      return res
    },

    async fetchCurrentRound(simulationId) {
      const res = await simulationAPI.getCurrentRound(simulationId)
      this.currentRound = res
      return res
    },

    async fetchRounds(simulationId) {
      const res = await simulationAPI.getRounds(simulationId)
      this.rounds = res.results || res
      return res
    },

    async fetchTeamStatuses(simulationId, params) {
      const res = await simulationAPI.getTeamStatuses(simulationId, params)
      this.teamStatuses = res.results || res
      return res
    },

    async fetchConfigs(params) {
      const res = await simulationAPI.getConfigs(params)
      this.configs = res.results || res
      return res
    },

    async createConfig(data) {
      return await simulationAPI.createConfig(data)
    },

    async createSimulation(data) {
      return await simulationAPI.createSimulation(data)
    },

    async startSimulation(id) {
      return await simulationAPI.startSimulation(id)
    },

    async processRound(id) {
      return await simulationAPI.processRound(id)
    },

    async processAll(id) {
      return await simulationAPI.processAll(id)
    },

    async submitDecision(data) {
      return await decisionAPI.submitDecision(data)
    },

    async getMyDecision(params) {
      return await decisionAPI.getMyDecision(params)
    },

    async getTeamDecisions(params) {
      const res = await decisionAPI.getTeamDecisions(params)
      return res
    },

    async getMyResults(params) {
      const res = await decisionAPI.getMyResults(params)
      this.results = res
      return res
    },

    async getRoundResults(params) {
      const res = await decisionAPI.getRoundResults(params)
      return res
    },

    async getComparison(params) {
      return await decisionAPI.getComparison(params)
    },

    async getRanking(params) {
      const res = await scoringAPI.getRanking(params)
      this.scores = res
      return res
    },

    async getFinalRanking(params) {
      const res = await scoringAPI.getFinalRanking(params)
      this.finalScores = res
      return res
    },

    async getRankingTrend(params) {
      const res = await scoringAPI.getTrend(params)
      this.rankingTrend = res
      return res
    },

    async setDeadline(id, hours) {
      return await simulationAPI.setDeadline(id, { hours })
    }
  }
})
