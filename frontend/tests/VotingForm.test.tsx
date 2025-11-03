import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { VotingForm } from '@/components/VotingForm'

// Mock the useVote hook
const mockSubmitVote = jest.fn()
const mockUseVote = jest.fn(() => ({
  submitVote: mockSubmitVote,
  isLoading: false,
  error: null,
  success: false,
}))

jest.mock('@/hooks/useVote', () => ({
  useVote: () => mockUseVote(),
}))

describe('VotingForm', () => {
  beforeEach(() => {
    jest.clearAllMocks()
    mockUseVote.mockReturnValue({
      submitVote: mockSubmitVote,
      isLoading: false,
      error: null,
      success: false,
    })
  })

  it('renders voting form correctly', () => {
    render(<VotingForm />)
    
    expect(screen.getByLabelText(/contestant last name/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /submit vote/i })).toBeInTheDocument()
  })

  it('disables submit button when input is empty', () => {
    render(<VotingForm />)
    
    const submitButton = screen.getByRole('button', { name: /submit vote/i })
    expect(submitButton).toBeDisabled()
  })

  it('enables submit button when input has value', async () => {
    const user = userEvent.setup()
    render(<VotingForm />)
    
    const input = screen.getByLabelText(/contestant last name/i)
    const submitButton = screen.getByRole('button', { name: /submit vote/i })
    
    await user.type(input, 'Smith')
    
    expect(submitButton).not.toBeDisabled()
  })

  it('shows validation error for invalid input', async () => {
    const user = userEvent.setup()
    render(<VotingForm />)
    
    const input = screen.getByLabelText(/contestant last name/i)
    const submitButton = screen.getByRole('button', { name: /submit vote/i })
    
    await user.type(input, 'Smith@123')
    await user.click(submitButton)
    
    await waitFor(() => {
      expect(screen.getByText(/name can only contain/i)).toBeInTheDocument()
    })
  })
})

