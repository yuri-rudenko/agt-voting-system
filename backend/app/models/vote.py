"""
Vote Model
SQLAlchemy ORM model for vote records.
"""

from sqlalchemy import Column, Integer, String, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base


class Vote(Base):
    """Vote model representing a vote for a contestant"""
    
    __tablename__ = "votes"
    
    # Primary key
    id: int = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Contestant information
    contestant_last_name: str = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Last name of the contestant being voted for"
    )
    
    # Timestamp
    created_at: DateTime = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
        comment="Timestamp when the vote was cast"
    )
    
    # Optional metadata for rate limiting and analytics
    ip_address: str | None = Column(
        String(45),
        nullable=True,
        comment="IP address of the voter (for IPv4 and IPv6 support)"
    )
    
    user_agent: str | None = Column(
        String(500),
        nullable=True,
        comment="User agent string for analytics"
    )
    
    # Indexes for performance
    __table_args__ = (
        Index("idx_contestant_name", "contestant_last_name"),
        Index("idx_created_at", "created_at"),
        Index("idx_contestant_created", "contestant_last_name", "created_at"),
    )
    
    def __repr__(self) -> str:
        return f"<Vote(id={self.id}, contestant='{self.contestant_last_name}', created_at='{self.created_at}')>"
    
    def to_dict(self) -> dict:
        """Convert vote instance to dictionary"""
        return {
            "id": self.id,
            "contestant_last_name": self.contestant_last_name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent
        }

