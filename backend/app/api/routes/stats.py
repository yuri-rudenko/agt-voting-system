"""
Statistics Routes
API endpoints for voting statistics and leaderboard.
"""

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Dict, Any
import logging

from app.database import get_db
from app.services.vote_service import VoteService
from app.schemas.error import ErrorResponse

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize service
vote_service = VoteService()


@router.get(
    "/votes/stats",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
    responses={
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Get voting statistics",
    description="Retrieve aggregated vote counts by contestant (leaderboard)"
)
async def get_voting_statistics(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get voting statistics showing vote counts per contestant.
    
    - **limit**: Maximum number of contestants to return (default: 100)
    
    Returns list of contestants with their vote counts, sorted by votes descending.
    """
    try:
        statistics = vote_service.get_vote_statistics(db=db, limit=limit)
        
        # Calculate total votes
        total_votes = sum(stat["vote_count"] for stat in statistics)
        
        return {
            "success": True,
            "data": statistics,
            "total_votes": total_votes,
            "contestant_count": len(statistics)
        }
    except Exception as e:
        logger.error(f"Error retrieving statistics: {e}", exc_info=True)
        error_response = ErrorResponse(
            error="Failed to retrieve statistics",
            detail="An error occurred while fetching voting statistics"
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response.model_dump()
        )

