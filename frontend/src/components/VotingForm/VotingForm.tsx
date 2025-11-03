'use client'

import { useState, useEffect } from 'react'
import {
  Box,
  TextField,
  Button,
  Alert,
  CircularProgress,
  Paper,
} from '@mui/material'
import { useVote } from '@/hooks/useVote'
import { validateLastName } from '@/utils/validators'

export function VotingForm() {
  const [lastName, setLastName] = useState('')
  const [validationError, setValidationError] = useState<string | null>(null)
  const { submitVote, isLoading, error, success } = useVote()

  useEffect(() => {
    // Clear form on success
    if (success) {
      setLastName('')
      setValidationError(null)
    }
  }, [success])

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    
    // Clear previous errors
    setValidationError(null)
    
    // Validate input
    const validationResult = validateLastName(lastName)
    if (!validationResult.isValid) {
      setValidationError(validationResult.error || 'Invalid input')
      return
    }
    
    // Submit vote
    await submitVote(lastName.trim())
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value
    setLastName(value)
    
    // Clear validation error when user starts typing
    if (validationError) {
      setValidationError(null)
    }
  }

  return (
    <Paper elevation={3} className="p-6">
      <Box component="form" onSubmit={handleSubmit} className="space-y-4">
        <TextField
          fullWidth
          label="Contestant Last Name"
          variant="outlined"
          value={lastName}
          onChange={handleChange}
          error={!!validationError}
          helperText={validationError || "Enter the contestant's last name"}
          disabled={isLoading}
          autoComplete="off"
          autoFocus
          inputProps={{
            maxLength: 100,
          }}
        />
        
        {error && (
          <Alert severity="error" className="mt-2">
            {error}
          </Alert>
        )}
        
        {success && (
          <Alert severity="success" className="mt-2">
            Vote submitted successfully!
          </Alert>
        )}
        
        <Button
          type="submit"
          variant="contained"
          fullWidth
          size="large"
          disabled={isLoading || !lastName.trim()}
          className="mt-4"
        >
          {isLoading ? (
            <>
              <CircularProgress size={20} className="mr-2" />
              Submitting...
            </>
          ) : (
            'Submit Vote'
          )}
        </Button>
      </Box>
    </Paper>
  )
}

