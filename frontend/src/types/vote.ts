/**
 * Vote-related type definitions
 */

export interface VoteRequest {
  contestant_last_name: string
}

export interface VoteResponse {
  success: boolean
  message: string
  contestant_last_name: string
  timestamp: string
}

