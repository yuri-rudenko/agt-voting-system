/**
 * API response type definitions
 */

import { VoteRequest, VoteResponse } from './vote'

export type { VoteRequest, VoteResponse }

export interface ApiError {
  success: false
  error: string
  detail?: string
  retry_after?: number
}

export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  detail?: string
}

