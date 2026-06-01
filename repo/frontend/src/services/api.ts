import axios from 'axios'
import type {
  DiscussionRequest,
  FullPipelineResponse,
  SessionInfo,
  FocusGroupReport
} from '@/types'

const API_BASE_URL = '/api/v1'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 600000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const focusGroupApi = {
  runFullPipeline: async (request: DiscussionRequest): Promise<FullPipelineResponse> => {
    const response = await apiClient.post('/run', request)
    return response.data
  },

  getSessions: async (): Promise<{ sessions: SessionInfo[] }> => {
    const response = await apiClient.get('/sessions')
    return response.data
  },

  getReport: async (sessionId: string): Promise<Blob> => {
    const response = await apiClient.get(`/report/${sessionId}`, {
      responseType: 'blob',
    })
    return response.data
  },

  getAudio: async (sessionId: string): Promise<Blob> => {
    const response = await apiClient.get(`/audio/${sessionId}`, {
      responseType: 'blob',
    })
    return response.data
  },

  healthCheck: async (): Promise<{ status: string; service: string }> => {
    const response = await apiClient.get('/health')
    return response.data
  },
}

export default focusGroupApi
