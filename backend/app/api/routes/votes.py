"""
Vote Routes
API endpoints for vote submission.
"""

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.schemas.vote import VoteRequest, VoteResponse
from app.schemas.error import ErrorResponse
from app.services.vote_service import VoteService

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize service
vote_service = VoteService()


def get_client_ip(request: Request) -> str | None:
    """Extract client IP address from request"""
    # Check for forwarded headers (when behind proxy)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Take first IP in chain
        return forwarded_for.split(",")[0].strip()
    
    # Check for real IP header
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    
    # Fallback to direct client
    if request.client:
        return request.client.host
    
    return None


def get_user_agent(request: Request) -> str | None:
    """Extract user agent from request"""
    return request.headers.get("User-Agent")


@router.post(
    "/votes",
    response_model=VoteResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Submit a vote",
    description="Submit a vote for a contestant by their last name"
)
async def submit_vote(
    vote_request: VoteRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Submit a vote for a contestant.
    
    - **contestant_last_name**: Last name of the contestant (1-100 characters)
    
    Returns success response with timestamp if vote is submitted successfully.
    """
    # Extract client information
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)
    
    # Process vote
    response, status_code = await vote_service.submit_vote(
        vote_request=vote_request,
        db=db,
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    # Return response with appropriate status code
    if status_code != 200:
        return JSONResponse(
            status_code=status_code,
            content=response.model_dump() if hasattr(response, 'model_dump') else response.dict()
        )
    return response

