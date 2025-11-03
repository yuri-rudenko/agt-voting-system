"""
Error Response Schemas
Standardized error response formats.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class ErrorResponse(BaseModel):
    """Schema for error responses"""
    
    success: bool = Field(default=False, description="Always false for errors")
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    retry_after: Optional[int] = Field(None, description="Seconds to wait before retry (for rate limits)")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": False,
                "error": "Validation error",
                "detail": "contestant_last_name is required"
            }
        }
    )

