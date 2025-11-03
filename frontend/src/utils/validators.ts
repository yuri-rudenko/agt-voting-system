/**
 * Validation utilities for form inputs
 */

export interface ValidationResult {
  isValid: boolean
  error?: string
}

/**
 * Validate contestant last name
 * @param name - Name to validate
 * @returns Validation result
 */
export function validateLastName(name: string): ValidationResult {
  if (!name || !name.trim()) {
    return {
      isValid: false,
      error: 'Contestant last name is required',
    }
  }

  const trimmed = name.trim()

  if (trimmed.length < 1) {
    return {
      isValid: false,
      error: 'Contestant last name cannot be empty',
    }
  }

  if (trimmed.length > 100) {
    return {
      isValid: false,
      error: 'Contestant last name must be 100 characters or less',
    }
  }

  // Allow letters, numbers, spaces, hyphens, apostrophes, and periods
  const pattern = /^[a-zA-Z0-9\s\-'\.]+$/
  if (!pattern.test(trimmed)) {
    return {
      isValid: false,
      error: 'Name can only contain letters, numbers, spaces, hyphens, apostrophes, and periods',
    }
  }

  return {
    isValid: true,
  }
}

