'use client'

import { Container, Typography, Box } from '@mui/material'
import { VotingForm } from '@/components/VotingForm'

export default function Home() {
  return (
    <Container maxWidth="sm" className="min-h-screen flex flex-col items-center justify-center py-8">
      <Box className="w-full max-w-md">
        <Typography 
          variant="h3" 
          component="h1" 
          className="text-center mb-2 font-bold"
          color="primary"
        >
          America&apos;s Got Talent
        </Typography>
        <Typography 
          variant="h6" 
          component="h2" 
          className="text-center mb-8 text-gray-600"
        >
          Vote for Your Favorite Contestant
        </Typography>
        <VotingForm />
      </Box>
    </Container>
  )
}

