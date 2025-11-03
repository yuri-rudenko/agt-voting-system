"""
Vote Service
Business logic for processing vote submissions.
"""

from sqlalchemy.orm import Session
from datetime import datetime
import logging

from app.models.vote import Vote
from app.schemas.vote import VoteRequest, VoteResponse
from app.schemas.error import ErrorResponse
from app.services.rate_limit_service import RateLimitService
from app.utils.validators import validate_contestant_name

logger = logging.getLogger(__name__)


class VoteService:
    """Service for handling vote-related operations"""
    
    def __init__(self):
        self.rate_limit_service = RateLimitService()
    
    async def submit_vote(
        self,
        vote_request: VoteRequest,
        db: Session,
        ip_address: str | None = None,
        user_agent: str | None = None
    ) -> tuple[VoteResponse | ErrorResponse, int]:
        """
        Submit a vote for a contestant.
        
        Args:
            vote_request: Vote request data
            db: Database session
            ip_address: Client IP address for rate limiting
            user_agent: User agent string for analytics
        
        Returns:
            Tuple of (response, HTTP status code)
        """
        try:
            # Validate contestant name format
            normalized_name = validate_contestant_name(vote_request.contestant_last_name)
            
            # Check rate limit
            identifier = ip_address or "unknown"
            is_allowed, retry_after = await self.rate_limit_service.check_rate_limit(identifier)
            
            if not is_allowed:
                error_response = ErrorResponse(
                    error="Rate limit exceeded",
                    detail="Too many requests. Please try again later.",
                    retry_after=retry_after
                )
                return error_response, 429
            
            # Create vote record
            vote = Vote(
                contestant_last_name=normalized_name,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            db.add(vote)
            db.commit()
            db.refresh(vote)
            
            logger.info(f"Vote submitted successfully: {vote.id} for {normalized_name}")
            
            # Return success response
            response = VoteResponse(
                message="Vote submitted successfully",
                contestant_last_name=normalized_name,
                timestamp=datetime.now()
            )
            return response, 200
            
        except ValueError as e:
            # Validation error
            logger.warning(f"Validation error: {e}")
            error_response = ErrorResponse(
                error="Validation error",
                detail=str(e)
            )
            return error_response, 400
            
        except Exception as e:
            # Database or other errors
            db.rollback()
            logger.error(f"Error submitting vote: {e}", exc_info=True)
            error_response = ErrorResponse(
                error="Internal server error",
                detail="An unexpected error occurred while processing your vote"
            )
            return error_response, 500
    
    def get_vote_statistics(self, db: Session, limit: int = 100) -> list[dict]:
        """
        Get voting statistics aggregated by contestant.
        
        Args:
            db: Database session
            limit: Maximum number of results to return
        
        Returns:
            List of dictionaries with contestant names and vote counts
        """
        try:
            from sqlalchemy import func
            
            # Aggregate votes by contestant last name
            results = db.query(
                Vote.contestant_last_name,
                func.count(Vote.id).label("vote_count")
            ).group_by(
                Vote.contestant_last_name
            ).order_by(
                func.count(Vote.id).desc()
            ).limit(limit).all()
            
            statistics = [
                {
                    "contestant_last_name": result.contestant_last_name,
                    "vote_count": result.vote_count
                }
                for result in results
            ]
            
            return statistics
            
        except Exception as e:
            logger.error(f"Error getting vote statistics: {e}")
            raise

