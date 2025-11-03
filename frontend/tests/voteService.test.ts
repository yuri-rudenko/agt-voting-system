import apiClient from '@/services/api'
import { submitVote } from '@/services/voteService'

jest.mock('@/services/api')

describe('voteService', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('submits vote successfully', async () => {
    const mockResponse = {
      success: true,
      message: 'Vote submitted successfully',
      contestant_last_name: 'Smith',
      timestamp: '2024-01-15T10:30:00Z',
    }

    ;(apiClient.post as jest.Mock).mockResolvedValue({
      data: mockResponse,
    })

    const result = await submitVote('Smith')

    expect(apiClient.post).toHaveBeenCalledWith('/votes', {
      contestant_last_name: 'Smith',
    })
    expect(result).toEqual(mockResponse)
  })

  it('handles API errors correctly', async () => {
    const mockError = {
      message: 'Validation error',
      response: {
        data: {
          success: false,
          error: 'Validation error',
          detail: 'Invalid input',
        },
      },
    }

    ;(apiClient.post as jest.Mock).mockRejectedValue(mockError)

    await expect(submitVote('')).rejects.toEqual(
      expect.objectContaining({
        success: false,
        error: expect.any(String),
      })
    )
  })
})

