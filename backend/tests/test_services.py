"""
Service Layer Tests
Tests for business logic services.
"""

import pytest
from app.schemas.vote import VoteRequest
from app.services.vote_service import VoteService
from app.services.rate_limit_service import RateLimitService
from app.utils.validators import validate_contestant_name


def test_validate_contestant_name_valid():
    """Test validating valid contestant names"""
    assert validate_contestant_name("Smith") == "Smith"
    assert validate_contestant_name("  smith  ") == "Smith"
    assert validate_contestant_name("O'Brien") == "O'Brien"
    assert validate_contestant_name("Smith-Jones") == "Smith-Jones"


def test_validate_contestant_name_invalid():
    """Test validating invalid contestant names"""
    with pytest.raises(ValueError):
        validate_contestant_name("")
    
    with pytest.raises(ValueError):
        validate_contestant_name("   ")
    
    with pytest.raises(ValueError):
        validate_contestant_name("Smith@123")  # Invalid character
    
    with pytest.raises(ValueError):
        validate_contestant_name("A" * 101)  # Too long


@pytest.mark.asyncio
async def test_rate_limit_service_allowed(mock_redis):
    """Test rate limit service when request is allowed"""
    service = RateLimitService()
    is_allowed, retry_after = await service.check_rate_limit("127.0.0.1")
    
    assert is_allowed is True
    assert retry_after is None


@pytest.mark.asyncio
async def test_vote_service_submit_success(db_session, mock_redis):
    """Test successful vote submission through service"""
    service = VoteService()
    vote_request = VoteRequest(contestant_last_name="Smith")
    
    response, status_code = await service.submit_vote(
        vote_request=vote_request,
        db=db_session,
        ip_address="127.0.0.1"
    )
    
    assert status_code == 200
    assert response.success is True
    assert response.contestant_last_name == "Smith"

