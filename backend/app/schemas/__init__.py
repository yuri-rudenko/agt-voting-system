"""
Pydantic Schemas Package
"""

from app.schemas.vote import VoteRequest, VoteResponse
from app.schemas.error import ErrorResponse

__all__ = ["VoteRequest", "VoteResponse", "ErrorResponse"]

