import { useState, useCallback, useEffect, useRef } from 'react'
import { submitVote } from '@/services/voteService'
import { VoteResponse } from '@/types/vote'
import { ApiError } from '@/types/api'

interface UseVoteReturn {
  submitVote: (lastName: string) => Promise<void>
  isLoading: boolean
  error: string | null
  success: boolean
}

/**
 * Custom hook for vote submission
 * Manages loading state, success state, and error handling
 */
export function useVote(): UseVoteReturn {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)
  const timeoutRef = useRef<NodeJS.Timeout | null>(null)

  // Cleanup timeout on unmount
  useEffect(() => {
    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current)
      }
    }
  }, [])

  const handleSubmitVote = useCallback(async (lastName: string) => {
    // Reset states
    setError(null)
    setSuccess(false)
    setIsLoading(true)

    try {
      const response: VoteResponse = await submitVote(lastName)
      
      if (response.success) {
        setSuccess(true)
        // Clear success message after 3 seconds
        timeoutRef.current = setTimeout(() => {
          setSuccess(false)
        }, 3000)
      } else {
        setError('Failed to submit vote')
      }
    } catch (err: any) {
      const apiError = err as ApiError
      setError(apiError.error || 'An unexpected error occurred')
    } finally {
      setIsLoading(false)
    }
  }, [])

  return {
    submitVote: handleSubmitVote,
    isLoading,
    error,
    success,
  }
}

