import apiClient from './api'
import { VoteRequest, VoteResponse, ApiError } from '@/types/api'

/**
 * Submit a vote for a contestant
 * @param lastName - Contestant's last name
 * @returns Promise resolving to VoteResponse
 * @throws Error if request fails
 */
export async function submitVote(lastName: string): Promise<VoteResponse> {
  try {
    const request: VoteRequest = {
      contestant_last_name: lastName,
    }
    
    const response = await apiClient.post<VoteResponse>('/votes', request)
    return response.data
  } catch (error: any) {
    // Transform axios error to our ApiError type
    const apiError: ApiError = {
      success: false,
      error: error.message || 'Failed to submit vote',
      detail: error.response?.data?.detail || undefined,
    }
    throw apiError
  }
}

