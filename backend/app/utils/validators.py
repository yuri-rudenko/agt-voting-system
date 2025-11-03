"""
Validation Utilities
Input validation functions for vote data.
"""

import re


def validate_contestant_name(name: str) -> str:
    """
    Validate and normalize contestant last name.
    
    Args:
        name: Raw contestant name input
    
    Returns:
        Normalized and validated name
    
    Raises:
        ValueError: If name is invalid
    """
    if not name:
        raise ValueError("Contestant name cannot be empty")
    
    # Trim whitespace
    name = name.strip()
    
    if not name:
        raise ValueError("Contestant name cannot be only whitespace")
    
    if len(name) > 100:
        raise ValueError("Contestant name must be 100 characters or less")
    
    # Allow letters, numbers, hyphens, spaces, and apostrophes
    # Common pattern for names: "O'Brien", "Smith-Jones", etc.
    pattern = r'^[a-zA-Z0-9\s\-\'\.]+$'
    if not re.match(pattern, name):
        raise ValueError(
            "Contestant name can only contain letters, numbers, spaces, hyphens, apostrophes, and periods"
        )
    
    # Capitalize first letter of each word (title case)
    # Handle special cases like "O'Brien", "McDonald"
    name_parts = name.split()
    normalized_parts = []
    
    for part in name_parts:
        if part:
            # Capitalize first character, lowercase the rest
            normalized_part = part[0].upper() + part[1:].lower() if len(part) > 1 else part.upper()
            normalized_parts.append(normalized_part)
    
    return " ".join(normalized_parts)

