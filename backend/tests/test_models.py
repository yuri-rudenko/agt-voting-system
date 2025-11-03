"""
Model Tests
Tests for database models.
"""

from datetime import datetime
from app.models.vote import Vote


def test_vote_model_creation(db_session):
    """Test creating a vote model instance"""
    vote = Vote(
        contestant_last_name="Smith",
        ip_address="192.168.1.1",
        user_agent="Mozilla/5.0"
    )
    
    assert vote.contestant_last_name == "Smith"
    assert vote.ip_address == "192.168.1.1"
    assert vote.user_agent == "Mozilla/5.0"
    assert vote.id is None  # Not yet saved
    assert vote.created_at is None  # Will be set by server_default


def test_vote_model_save(db_session):
    """Test saving a vote to database"""
    vote = Vote(contestant_last_name="Smith")
    
    db_session.add(vote)
    db_session.commit()
    db_session.refresh(vote)
    
    assert vote.id is not None
    assert vote.created_at is not None
    assert isinstance(vote.created_at, datetime)


def test_vote_model_to_dict(db_session):
    """Test vote model to_dict method"""
    vote = Vote(
        contestant_last_name="Smith",
        ip_address="192.168.1.1"
    )
    
    db_session.add(vote)
    db_session.commit()
    db_session.refresh(vote)
    
    vote_dict = vote.to_dict()
    
    assert vote_dict["id"] == vote.id
    assert vote_dict["contestant_last_name"] == "Smith"
    assert vote_dict["ip_address"] == "192.168.1.1"
    assert "created_at" in vote_dict

