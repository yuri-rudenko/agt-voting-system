"""
Vote Schemas
Pydantic models for request/response validation and serialization.
"""

from pydantic import BaseModel, Field, field_validator, ConfigDict
from datetime import datetime


class VoteRequest(BaseModel):
    """Schema for vote submission request"""
    
    contestant_last_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Last name of the contestant",
        examples=["Smith"]
    )
    
    @field_validator("contestant_last_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate and normalize contestant name"""
        if not v:
            raise ValueError("contestant_last_name cannot be empty")
        # Trim whitespace
        v = v.strip()
        if not v:
            raise ValueError("contestant_last_name cannot be only whitespace")
        if len(v) > 100:
            raise ValueError("contestant_last_name must be 100 characters or less")
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "contestant_last_name": "Smith"
            }
        }
    )


class VoteResponse(BaseModel):
    """Schema for successful vote submission response"""
    
    success: bool = Field(default=True, description="Operation success status")
    message: str = Field(..., description="Success message")
    contestant_last_name: str = Field(..., description="Echo of submitted contestant name")
    timestamp: datetime = Field(..., description="When the vote was processed")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "message": "Vote submitted successfully",
                "contestant_last_name": "Smith",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }
    )

