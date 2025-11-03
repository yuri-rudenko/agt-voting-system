# America's Got Talent Voting System - Initial Design Document

## Project Overview

This document contains the complete initial design for all files, components, and configurations needed to implement the voting system. Each file is described with its full structure, purpose, and implementation details following modern best practices and OOP principles.

---

## Table of Contents

1. [Backend Files](#backend-files)
2. [Frontend Files](#frontend-files)
3. [Configuration Files](#configuration-files)
4. [Docker Files](#docker-files)
5. [Test Files](#test-files)
6. [Documentation Files](#documentation-files)

---

## Backend Files

### Root Backend Files

#### `backend/requirements.txt`
**Purpose**: Python dependencies for the backend service

**Content**:
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
redis==5.0.1
pydantic==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
psycopg2-binary==2.9.9
alembic==1.12.1
```

---

#### `backend/Dockerfile`
**Purpose**: Docker container definition for backend service

**Content**:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run uvicorn server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

---

#### `backend/README.md`
**Purpose**: Backend setup and usage documentation

**Content**:
```markdown
# Backend Service - America's Got Talent Voting System

## Overview
FastAPI-based backend service for handling vote submissions with rate limiting and data persistence.

## Setup

### Prerequisites
- Python 3.11+
- PostgreSQL (or SQLite for development)
- Redis

### Installation

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/voting_db
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
RATE_LIMIT_MAX_REQUESTS=10
RATE_LIMIT_WINDOW_SECONDS=60
CORS_ORIGINS=http://localhost:3000
ENVIRONMENT=development
```

4. Run migrations (if using Alembic):
```bash
alembic upgrade head
```

5. Start server:
```bash
uvicorn app.main:app --reload
```

## API Documentation
Once server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Testing
```bash
pytest
pytest --cov=app --cov-report=html
```

## Environment Variables
- `DATABASE_URL`: Database connection string
- `REDIS_HOST`: Redis host address
- `REDIS_PORT`: Redis port number
- `REDIS_DB`: Redis database number
- `RATE_LIMIT_MAX_REQUESTS`: Maximum requests per window
- `RATE_LIMIT_WINDOW_SECONDS`: Time window in seconds
- `CORS_ORIGINS`: Comma-separated list of allowed origins
- `ENVIRONMENT`: Environment name (development/production)
```

---

### Application Core Files

#### `backend/app/__init__.py`
**Purpose**: Package initialization file

**Content**:
```python
"""
America's Got Talent Voting System - Backend Application
"""

__version__ = "1.0.0"
```

---

#### `backend/app/main.py`
**Purpose**: FastAPI application entry point with CORS, middleware, and route registration

**Content**:
```python
"""
FastAPI Application Entry Point
Initializes the FastAPI app, configures CORS, registers routes, and sets up lifecycle events.
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database import init_db, close_db
from app.redis_client import init_redis, close_redis
from app.api.routes import votes, stats

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events"""
    # Startup
    logger.info("Starting application...")
    await init_db()
    await init_redis()
    logger.info("Application started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    await close_db()
    await close_redis()
    logger.info("Application shutdown complete")


# Initialize FastAPI app
app = FastAPI(
    title="America's Got Talent Voting API",
    description="API for submitting votes for contestants",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unhandled exceptions globally"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": "An unexpected error occurred"
        }
    )


# Register routers
app.include_router(votes.router, prefix="/api", tags=["votes"])
app.include_router(stats.router, prefix="/api", tags=["stats"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "America's Got Talent Voting API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
```

---

#### `backend/app/config.py`
**Purpose**: Configuration management using pydantic-settings for environment variables

**Content**:
```python
"""
Application Configuration
Manages environment variables and application settings using pydantic-settings.
"""

from pydantic_settings import BaseSettings
from typing import List
import os
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./voting.db"
    
    # Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str | None = None
    
    # Rate Limiting Configuration
    RATE_LIMIT_MAX_REQUESTS: int = 10
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # Environment
    ENVIRONMENT: str = "development"
    
    # API Configuration
    API_V1_PREFIX: str = "/api"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Global settings instance
settings = get_settings()
```

---

#### `backend/app/database.py`
**Purpose**: SQLAlchemy database setup, session management, and dependency injection

**Content**:
```python
"""
Database Configuration and Session Management
Handles SQLAlchemy engine, session management, and database initialization.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
import logging

from app.config import settings

logger = logging.getLogger(__name__)

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    echo=settings.ENVIRONMENT == "development"
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


async def init_db():
    """Initialize database tables"""
    try:
        # Import all models to ensure they're registered
        from app.models import vote
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


async def close_db():
    """Close database connections"""
    try:
        engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Error closing database: {e}")


def get_db() -> Session:
    """
    Dependency function for FastAPI to get database session.
    Usage:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    """
    Context manager for database sessions (for use outside FastAPI routes).
    Usage:
        with get_db_context() as db:
            # use db
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
```

---

#### `backend/app/redis_client.py`
**Purpose**: Redis connection management and utility functions

**Content**:
```python
"""
Redis Client Configuration
Manages Redis connections, provides connection pool, and handles errors gracefully.
"""

import redis.asyncio as redis
from redis.asyncio import Redis
import logging

from app.config import settings

logger = logging.getLogger(__name__)

# Global Redis connection pool
redis_client: Redis | None = None


async def init_redis():
    """Initialize Redis connection pool"""
    global redis_client
    try:
        redis_client = await redis.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
            password=settings.REDIS_PASSWORD,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True
        )
        # Test connection
        await redis_client.ping()
        logger.info("Redis connection established successfully")
    except Exception as e:
        logger.warning(f"Failed to connect to Redis: {e}. Rate limiting may not work.")
        redis_client = None


async def close_redis():
    """Close Redis connection pool"""
    global redis_client
    if redis_client:
        try:
            await redis_client.close()
            logger.info("Redis connection closed")
        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")
        finally:
            redis_client = None


def get_redis() -> Redis | None:
    """Get Redis client instance"""
    return redis_client
```

---

### Models

#### `backend/app/models/__init__.py`
**Purpose**: Models package initialization

**Content**:
```python
"""
Database Models Package
"""

from app.models.vote import Vote

__all__ = ["Vote"]
```

---

#### `backend/app/models/vote.py`
**Purpose**: SQLAlchemy ORM model representing vote records

**Content**:
```python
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
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Contestant information
    contestant_last_name = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Last name of the contestant being voted for"
    )
    
    # Timestamp
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
        comment="Timestamp when the vote was cast"
    )
    
    # Optional metadata for rate limiting and analytics
    ip_address = Column(
        String(45),
        nullable=True,
        comment="IP address of the voter (for IPv4 and IPv6 support)"
    )
    
    user_agent = Column(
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
```

---

### Schemas

#### `backend/app/schemas/__init__.py`
**Purpose**: Schemas package initialization

**Content**:
```python
"""
Pydantic Schemas Package
"""

from app.schemas.vote import VoteRequest, VoteResponse
from app.schemas.error import ErrorResponse

__all__ = ["VoteRequest", "VoteResponse", "ErrorResponse"]
```

---

#### `backend/app/schemas/vote.py`
**Purpose**: Pydantic schemas for vote request/response validation

**Content**:
```python
"""
Vote Schemas
Pydantic models for request/response validation and serialization.
"""

from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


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
    
    class Config:
        json_schema_extra = {
            "example": {
                "contestant_last_name": "Smith"
            }
        }


class VoteResponse(BaseModel):
    """Schema for successful vote submission response"""
    
    success: bool = Field(default=True, description="Operation success status")
    message: str = Field(..., description="Success message")
    contestant_last_name: str = Field(..., description="Echo of submitted contestant name")
    timestamp: datetime = Field(..., description="When the vote was processed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Vote submitted successfully",
                "contestant_last_name": "Smith",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }
```

---

#### `backend/app/schemas/error.py`
**Purpose**: Error response schemas

**Content**:
```python
"""
Error Response Schemas
Standardized error response formats.
"""

from pydantic import BaseModel, Field
from typing import Optional


class ErrorResponse(BaseModel):
    """Schema for error responses"""
    
    success: bool = Field(default=False, description="Always false for errors")
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    retry_after: Optional[int] = Field(None, description="Seconds to wait before retry (for rate limits)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": "Validation error",
                "detail": "contestant_last_name is required"
            }
        }
```

---

### Services

#### `backend/app/services/__init__.py`
**Purpose**: Services package initialization

**Content**:
```python
"""
Business Logic Services Package
"""

from app.services.vote_service import VoteService
from app.services.rate_limit_service import RateLimitService

__all__ = ["VoteService", "RateLimitService"]
```

---

#### `backend/app/services/rate_limit_service.py`
**Purpose**: Rate limiting service using Redis with sliding window algorithm

**Content**:
```python
"""
Rate Limiting Service
Implements Redis-based rate limiting using sliding window algorithm.
"""

from datetime import datetime, timedelta
import logging
from typing import Optional
from app.redis_client import get_redis
from app.config import settings

logger = logging.getLogger(__name__)


class RateLimitService:
    """Service for managing rate limits using Redis"""
    
    def __init__(self):
        self.max_requests = settings.RATE_LIMIT_MAX_REQUESTS
        self.window_seconds = settings.RATE_LIMIT_WINDOW_SECONDS
    
    async def check_rate_limit(self, identifier: str) -> tuple[bool, Optional[int]]:
        """
        Check if identifier has exceeded rate limit.
        
        Args:
            identifier: Unique identifier (e.g., IP address)
        
        Returns:
            Tuple of (is_allowed, retry_after_seconds)
            - is_allowed: True if request is allowed, False if rate limited
            - retry_after_seconds: Seconds to wait before retry (None if allowed)
        """
        redis_client = get_redis()
        
        if not redis_client:
            # If Redis is unavailable, allow request (fail-open)
            logger.warning("Redis unavailable, allowing request without rate limiting")
            return True, None
        
        try:
            key = f"rate_limit:{identifier}:votes"
            now = datetime.now()
            window_start = now - timedelta(seconds=self.window_seconds)
            
            # Use sliding window: count requests in the time window
            # Implementation using sorted set for precise sliding window
            
            # Get current count in window
            # Using a sorted set with timestamps as scores
            pipeline = redis_client.pipeline()
            
            # Remove old entries (outside window)
            pipeline.zremrangebyscore(key, 0, window_start.timestamp())
            
            # Count current entries in window
            pipeline.zcard(key)
            
            # Add current request
            pipeline.zadd(key, {str(now.timestamp()): now.timestamp()})
            
            # Set expiration
            pipeline.expire(key, self.window_seconds)
            
            results = await pipeline.execute()
            current_count = results[1]
            
            if current_count >= self.max_requests:
                # Calculate retry after
                oldest_timestamp = await redis_client.zrange(key, 0, 0, withscores=True)
                if oldest_timestamp:
                    oldest_time = datetime.fromtimestamp(oldest_timestamp[0][1])
                    retry_after = int((oldest_time + timedelta(seconds=self.window_seconds) - now).total_seconds())
                    retry_after = max(1, retry_after)  # At least 1 second
                else:
                    retry_after = self.window_seconds
                
                logger.warning(f"Rate limit exceeded for {identifier}: {current_count}/{self.max_requests}")
                return False, retry_after
            
            logger.debug(f"Rate limit check passed for {identifier}: {current_count + 1}/{self.max_requests}")
            return True, None
            
        except Exception as e:
            # On error, allow request (fail-open)
            logger.error(f"Error checking rate limit: {e}")
            return True, None
    
    async def get_remaining_requests(self, identifier: str) -> int:
        """
        Get remaining requests for identifier.
        
        Args:
            identifier: Unique identifier (e.g., IP address)
        
        Returns:
            Number of remaining requests in current window
        """
        redis_client = get_redis()
        
        if not redis_client:
            return self.max_requests
        
        try:
            key = f"rate_limit:{identifier}:votes"
            now = datetime.now()
            window_start = now - timedelta(seconds=self.window_seconds)
            
            # Remove old entries
            await redis_client.zremrangebyscore(key, 0, window_start.timestamp())
            
            # Get current count
            count = await redis_client.zcard(key)
            remaining = max(0, self.max_requests - count)
            
            return remaining
        except Exception as e:
            logger.error(f"Error getting remaining requests: {e}")
            return self.max_requests
```

---

#### `backend/app/services/vote_service.py`
**Purpose**: Business logic layer for vote processing

**Content**:
```python
"""
Vote Service
Business logic for processing vote submissions.
"""

from sqlalchemy.orm import Session
from datetime import datetime
import logging
import re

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
```

---

### Utilities

#### `backend/app/utils/__init__.py`
**Purpose**: Utilities package initialization

**Content**:
```python
"""
Utility Functions Package
"""

from app.utils.validators import validate_contestant_name

__all__ = ["validate_contestant_name"]
```

---

#### `backend/app/utils/validators.py`
**Purpose**: Input validation utilities

**Content**:
```python
"""
Validation Utilities
Input validation functions for vote data.
"""

import re
from typing import Optional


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
```

---

### API Routes

#### `backend/app/api/__init__.py`
**Purpose**: API package initialization

**Content**:
```python
"""
API Routes Package
"""

__all__ = []
```

---

#### `backend/app/api/routes/__init__.py`
**Purpose**: Routes package initialization

**Content**:
```python
"""
API Routes Package
"""

from app.api.routes import votes, stats

__all__ = ["votes", "stats"]
```

---

#### `backend/app/api/routes/votes.py`
**Purpose**: Vote-related API endpoints

**Content**:
```python
"""
Vote Routes
API endpoints for vote submission.
"""

from fastapi import APIRouter, Depends, Request, status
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
    return response
```

---

#### `backend/app/api/routes/stats.py`
**Purpose**: Statistics/leaderboard API endpoints (optional feature)

**Content**:
```python
"""
Statistics Routes
API endpoints for voting statistics and leaderboard.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List, Dict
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
    response_model=Dict,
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
        return error_response
```

---

### Test Files

#### `backend/tests/__init__.py`
**Purpose**: Tests package initialization

**Content**:
```python
"""
Test Suite Package
"""

__all__ = []
```

---

#### `backend/tests/conftest.py`
**Purpose**: Pytest configuration and fixtures

**Content**:
```python
"""
Pytest Configuration and Fixtures
Shared test fixtures and configuration.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from typing import Generator

from app.database import Base, get_db
from app.main import app
from app.config import settings


# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session() -> Generator:
    """Create a fresh database session for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session) -> Generator:
    """Create a test client with database override"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_vote_data():
    """Sample vote data for testing"""
    return {
        "contestant_last_name": "Smith"
    }


@pytest.fixture
def mock_redis(monkeypatch):
    """Mock Redis client for testing"""
    class MockRedis:
        def __init__(self):
            self.data = {}
        
        async def ping(self):
            return True
        
        async def zremrangebyscore(self, key, min_score, max_score):
            return 0
        
        async def zcard(self, key):
            return self.data.get(key, 0)
        
        async def zadd(self, key, mapping):
            if key not in self.data:
                self.data[key] = 0
            self.data[key] += 1
            return 1
        
        async def expire(self, key, seconds):
            return True
        
        async def zrange(self, key, start, end, withscores=False):
            return []
        
        async def close(self):
            pass
    
    mock = MockRedis()
    monkeypatch.setattr("app.redis_client.redis_client", mock)
    return mock
```

---

#### `backend/tests/test_votes.py`
**Purpose**: Vote endpoint integration tests

**Content**:
```python
"""
Vote Endpoint Tests
Integration tests for vote submission endpoints.
"""

import pytest
from fastapi import status


def test_submit_vote_success(client, sample_vote_data):
    """Test successful vote submission"""
    response = client.post("/api/votes", json=sample_vote_data)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Vote submitted successfully"
    assert data["contestant_last_name"] == "Smith"
    assert "timestamp" in data


def test_submit_vote_validation_error_empty_name(client):
    """Test vote submission with empty name"""
    response = client.post("/api/votes", json={"contestant_last_name": ""})
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_submit_vote_validation_error_missing_field(client):
    """Test vote submission with missing field"""
    response = client.post("/api/votes", json={})
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_submit_vote_name_normalization(client):
    """Test that names are normalized (trimmed, title case)"""
    response = client.post(
        "/api/votes",
        json={"contestant_last_name": "  smith  "}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["contestant_last_name"] == "Smith"


def test_submit_multiple_votes(client, sample_vote_data):
    """Test submitting multiple votes"""
    # Submit first vote
    response1 = client.post("/api/votes", json=sample_vote_data)
    assert response1.status_code == status.HTTP_200_OK
    
    # Submit second vote
    response2 = client.post("/api/votes", json=sample_vote_data)
    assert response2.status_code == status.HTTP_200_OK
    
    # Both should succeed
    assert response1.json()["success"] is True
    assert response2.json()["success"] is True
```

---

#### `backend/tests/test_models.py`
**Purpose**: Database model tests

**Content**:
```python
"""
Model Tests
Tests for database models.
"""

import pytest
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
```

---

#### `backend/tests/test_services.py`
**Purpose**: Service layer tests

**Content**:
```python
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
```

---

## Frontend Files

### Root Frontend Files

#### `frontend/package.json`
**Purpose**: Node.js dependencies and scripts

**Content**:
```json
{
  "name": "agt-voting-frontend",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint",
    "test": "jest",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage"
  },
  "dependencies": {
    "next": "14.0.4",
    "react": "18.2.0",
    "react-dom": "18.2.0",
    "@mui/material": "^5.14.20",
    "@emotion/react": "^11.11.1",
    "@emotion/styled": "^11.11.0",
    "axios": "^1.6.2",
    "tailwindcss": "^3.3.6",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32"
  },
  "devDependencies": {
    "@types/node": "^20.10.5",
    "@types/react": "^18.2.45",
    "@types/react-dom": "^18.2.18",
    "typescript": "^5.3.3",
    "jest": "^29.7.0",
    "@testing-library/react": "^14.1.2",
    "@testing-library/jest-dom": "^6.1.5",
    "@testing-library/user-event": "^14.5.1",
    "jest-environment-jsdom": "^29.7.0",
    "@types/jest": "^29.5.11"
  }
}
```

---

#### `frontend/tsconfig.json`
**Purpose**: TypeScript configuration

**Content**:
```json
{
  "compilerOptions": {
    "target": "ES2020",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [
      {
        "name": "next"
      }
    ],
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
```

---

#### `frontend/next.config.js`
**Purpose**: Next.js configuration

**Content**:
```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  images: {
    domains: [],
  },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
}

module.exports = nextConfig
```

---

#### `frontend/tailwind.config.js`
**Purpose**: Tailwind CSS configuration

**Content**:
```javascript
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#f0f9ff',
          100: '#e0f2fe',
          500: '#0ea5e9',
          600: '#0284c7',
          700: '#0369a1',
        },
      },
    },
  },
  plugins: [],
  corePlugins: {
    preflight: false, // Disable Tailwind base styles to avoid conflicts with MUI
  },
}
```

---

#### `frontend/postcss.config.js`
**Purpose**: PostCSS configuration for Tailwind

**Content**:
```javascript
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

---

#### `frontend/jest.config.js`
**Purpose**: Jest configuration for testing

**Content**:
```javascript
const nextJest = require('next/jest')

const createJestConfig = nextJest({
  // Provide the path to your Next.js app to load next.config.js and .env files in your test environment
  dir: './',
})

// Add any custom config to be passed to Jest
const customJestConfig = {
  setupFilesAfterEnv: ['<rootDir>/tests/__setup__.tsx'],
  testEnvironment: 'jest-environment-jsdom',
  moduleNameMapper: {
    '^@/(.*)$': '<rootDir>/src/$1',
  },
  collectCoverageFrom: [
    'src/**/*.{js,jsx,ts,tsx}',
    '!src/**/*.d.ts',
    '!src/**/*.stories.{js,jsx,ts,tsx}',
  ],
  coverageThreshold: {
    global: {
      branches: 70,
      functions: 70,
      lines: 70,
      statements: 70,
    },
  },
}

// createJestConfig is exported this way to ensure that next/jest can load the Next.js config which is async
module.exports = createJestConfig(customJestConfig)
```

---

#### `frontend/Dockerfile`
**Purpose**: Docker container definition for frontend

**Content**:
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm ci

# Copy application code
COPY . .

# Build application
RUN npm run build

# Production stage
FROM node:18-alpine AS runner

WORKDIR /app

ENV NODE_ENV=production

# Copy necessary files
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static

# Expose port
EXPOSE 3000

ENV PORT=3000

# Start server
CMD ["node", "server.js"]
```

**Note**: For the Dockerfile to work with Next.js standalone output, update `next.config.js`:
```javascript
output: 'standalone',
```

---

#### `frontend/README.md`
**Purpose**: Frontend setup and usage documentation

**Content**:
```markdown
# Frontend Application - America's Got Talent Voting System

## Overview
Next.js 14+ frontend application with TypeScript, Material-UI, and TailwindCSS for voting interface.

## Setup

### Prerequisites
- Node.js 18+
- npm or yarn

### Installation

1. Install dependencies:
```bash
npm install
```

2. Create `.env.local` file:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. Run development server:
```bash
npm run dev
```

Application will be available at http://localhost:3000

## Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint
- `npm test` - Run tests
- `npm run test:watch` - Run tests in watch mode
- `npm run test:coverage` - Run tests with coverage report

## Project Structure

- `src/app/` - Next.js App Router pages and layouts
- `src/components/` - React components
- `src/services/` - API service layer
- `src/hooks/` - Custom React hooks
- `src/types/` - TypeScript type definitions
- `src/utils/` - Utility functions
- `src/theme/` - Material-UI theme configuration
- `tests/` - Test files

## Technology Stack

- Next.js 14+ (App Router)
- TypeScript
- Material-UI (MUI)
- Emotion (CSS-in-JS)
- TailwindCSS
- Axios
- Jest & React Testing Library
```

---

### Application Core Files

#### `frontend/src/app/layout.tsx`
**Purpose**: Root layout component with MUI ThemeProvider

**Content**:
```typescript
import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import { ThemeProvider } from '@mui/material/styles'
import CssBaseline from '@mui/material/CssBaseline'
import { theme } from '@/theme/theme'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: "America's Got Talent - Voting System",
  description: 'Vote for your favorite contestants',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <ThemeProvider theme={theme}>
          <CssBaseline />
          {children}
        </ThemeProvider>
      </body>
    </html>
  )
}
```

---

#### `frontend/src/app/page.tsx`
**Purpose**: Home page with voting form

**Content**:
```typescript
'use client'

import { Container, Typography, Box } from '@mui/material'
import { VotingForm } from '@/components/VotingForm'

export default function Home() {
  return (
    <Container maxWidth="sm" className="min-h-screen flex flex-col items-center justify-center py-8">
      <Box className="w-full max-w-md">
        <Typography 
          variant="h3" 
          component="h1" 
          className="text-center mb-2 font-bold"
          color="primary"
        >
          America&apos;s Got Talent
        </Typography>
        <Typography 
          variant="h6" 
          component="h2" 
          className="text-center mb-8 text-gray-600"
        >
          Vote for Your Favorite Contestant
        </Typography>
        <VotingForm />
      </Box>
    </Container>
  )
}
```

---

#### `frontend/src/app/globals.css`
**Purpose**: Global styles with Tailwind imports

**Content**:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --foreground-rgb: 0, 0, 0;
  --background-start-rgb: 214, 219, 220;
  --background-end-rgb: 255, 255, 255;
}

@media (prefers-color-scheme: dark) {
  :root {
    --foreground-rgb: 255, 255, 255;
    --background-start-rgb: 0, 0, 0;
    --background-end-rgb: 0, 0, 0;
  }
}

body {
  color: rgb(var(--foreground-rgb));
  background: linear-gradient(
      to bottom,
      transparent,
      rgb(var(--background-end-rgb))
    )
    rgb(var(--background-start-rgb));
}
```

---

### Components

#### `frontend/src/components/VotingForm/VotingForm.tsx`
**Purpose**: Main voting form component

**Content**:
```typescript
'use client'

import { useState } from 'react'
import {
  Box,
  TextField,
  Button,
  Alert,
  CircularProgress,
  Paper,
} from '@mui/material'
import { useVote } from '@/hooks/useVote'
import { validateLastName } from '@/utils/validators'

export function VotingForm() {
  const [lastName, setLastName] = useState('')
  const [validationError, setValidationError] = useState<string | null>(null)
  const { submitVote, isLoading, error, success } = useVote()

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    
    // Clear previous errors
    setValidationError(null)
    
    // Validate input
    const validationResult = validateLastName(lastName)
    if (!validationResult.isValid) {
      setValidationError(validationResult.error || 'Invalid input')
      return
    }
    
    // Submit vote
    await submitVote(lastName.trim())
    
    // Clear form on success
    if (success) {
      setLastName('')
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value
    setLastName(value)
    
    // Clear validation error when user starts typing
    if (validationError) {
      setValidationError(null)
    }
  }

  return (
    <Paper elevation={3} className="p-6">
      <Box component="form" onSubmit={handleSubmit} className="space-y-4">
        <TextField
          fullWidth
          label="Contestant Last Name"
          variant="outlined"
          value={lastName}
          onChange={handleChange}
          error={!!validationError}
          helperText={validationError || "Enter the contestant's last name"}
          disabled={isLoading}
          autoComplete="off"
          autoFocus
          inputProps={{
            maxLength: 100,
          }}
        />
        
        {error && (
          <Alert severity="error" className="mt-2">
            {error}
          </Alert>
        )}
        
        {success && (
          <Alert severity="success" className="mt-2">
            Vote submitted successfully!
          </Alert>
        )}
        
        <Button
          type="submit"
          variant="contained"
          fullWidth
          size="large"
          disabled={isLoading || !lastName.trim()}
          className="mt-4"
        >
          {isLoading ? (
            <>
              <CircularProgress size={20} className="mr-2" />
              Submitting...
            </>
          ) : (
            'Submit Vote'
          )}
        </Button>
      </Box>
    </Paper>
  )
}
```

---

#### `frontend/src/components/VotingForm/index.tsx`
**Purpose**: VotingForm component export

**Content**:
```typescript
export { VotingForm } from './VotingForm'
```

---

### Services

#### `frontend/src/services/api.ts`
**Purpose**: Axios instance configuration

**Content**:
```typescript
import axios, { AxiosInstance, AxiosError, AxiosRequestConfig, AxiosResponse } from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
apiClient.interceptors.request.use(
  (config: AxiosRequestConfig) => {
    // Add any auth tokens here if needed in future
    return config
  },
  (error: AxiosError) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    return response
  },
  (error: AxiosError) => {
    // Handle common errors
    if (error.response) {
      // Server responded with error status
      const status = error.response.status
      
      if (status === 429) {
        // Rate limit exceeded
        const retryAfter = (error.response.data as any)?.retry_after
        error.message = retryAfter
          ? `Too many requests. Please try again in ${retryAfter} seconds.`
          : 'Too many requests. Please try again later.'
      } else if (status >= 500) {
        error.message = 'Server error. Please try again later.'
      } else if (status === 400) {
        // Use error detail from response if available
        const errorData = error.response.data as any
        if (errorData?.detail) {
          error.message = errorData.detail
        }
      }
    } else if (error.request) {
      // Request made but no response received
      error.message = 'Network error. Please check your connection.'
    }
    
    return Promise.reject(error)
  }
)

export default apiClient
```

---

#### `frontend/src/services/voteService.ts`
**Purpose**: Vote API service

**Content**:
```typescript
import apiClient from './api'
import { VoteRequest, VoteResponse, ApiError } from '@/types/api'

/**
 * Submit a vote for a contestant
 * @param lastName - Contestant's last name
 * @returns Promise resolving to VoteResponse
 * @throws Error if request fails
 */
export async function submitVote(lastName: string): Promise<VoteResponse> {
  try {
    const request: VoteRequest = {
      contestant_last_name: lastName,
    }
    
    const response = await apiClient.post<VoteResponse>('/votes', request)
    return response.data
  } catch (error: any) {
    // Transform axios error to our ApiError type
    const apiError: ApiError = {
      success: false,
      error: error.message || 'Failed to submit vote',
      detail: error.response?.data?.detail || undefined,
    }
    throw apiError
  }
}
```

---

### Types

#### `frontend/src/types/vote.ts`
**Purpose**: Vote-related TypeScript types

**Content**:
```typescript
/**
 * Vote-related type definitions
 */

export interface VoteRequest {
  contestant_last_name: string
}

export interface VoteResponse {
  success: boolean
  message: string
  contestant_last_name: string
  timestamp: string
}
```

---

#### `frontend/src/types/api.ts`
**Purpose**: API response types

**Content**:
```typescript
/**
 * API response type definitions
 */

import { VoteRequest, VoteResponse } from './vote'

export type { VoteRequest, VoteResponse }

export interface ApiError {
  success: false
  error: string
  detail?: string
  retry_after?: number
}

export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  detail?: string
}
```

---

### Hooks

#### `frontend/src/hooks/useVote.ts`
**Purpose**: Custom React hook for vote submission

**Content**:
```typescript
import { useState, useCallback } from 'react'
import { submitVote } from '@/services/voteService'
import { VoteResponse } from '@/types/vote'
import { ApiError } from '@/types/api'

interface UseVoteReturn {
  submitVote: (lastName: string) => Promise<void>
  isLoading: boolean
  error: string | null
  success: boolean
}

/**
 * Custom hook for vote submission
 * Manages loading state, success state, and error handling
 */
export function useVote(): UseVoteReturn {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  const handleSubmitVote = useCallback(async (lastName: string) => {
    // Reset states
    setError(null)
    setSuccess(false)
    setIsLoading(true)

    try {
      const response: VoteResponse = await submitVote(lastName)
      
      if (response.success) {
        setSuccess(true)
        // Clear success message after 3 seconds
        setTimeout(() => {
          setSuccess(false)
        }, 3000)
      } else {
        setError('Failed to submit vote')
      }
    } catch (err: any) {
      const apiError = err as ApiError
      setError(apiError.error || 'An unexpected error occurred')
    } finally {
      setIsLoading(false)
    }
  }, [])

  return {
    submitVote: handleSubmitVote,
    isLoading,
    error,
    success,
  }
}
```

---

### Utils

#### `frontend/src/utils/validators.ts`
**Purpose**: Form validation utilities

**Content**:
```typescript
/**
 * Validation utilities for form inputs
 */

export interface ValidationResult {
  isValid: boolean
  error?: string
}

/**
 * Validate contestant last name
 * @param name - Name to validate
 * @returns Validation result
 */
export function validateLastName(name: string): ValidationResult {
  if (!name || !name.trim()) {
    return {
      isValid: false,
      error: 'Contestant last name is required',
    }
  }

  const trimmed = name.trim()

  if (trimmed.length < 1) {
    return {
      isValid: false,
      error: 'Contestant last name cannot be empty',
    }
  }

  if (trimmed.length > 100) {
    return {
      isValid: false,
      error: 'Contestant last name must be 100 characters or less',
    }
  }

  // Allow letters, numbers, spaces, hyphens, apostrophes, and periods
  const pattern = /^[a-zA-Z0-9\s\-'\.]+$/
  if (!pattern.test(trimmed)) {
    return {
      isValid: false,
      error: 'Name can only contain letters, numbers, spaces, hyphens, apostrophes, and periods',
    }
  }

  return {
    isValid: true,
  }
}
```

---

### Theme

#### `frontend/src/theme/theme.ts`
**Purpose**: Material-UI theme configuration

**Content**:
```typescript
import { createTheme } from '@mui/material/styles'

export const theme = createTheme({
  palette: {
    primary: {
      main: '#0ea5e9',
      light: '#38bdf8',
      dark: '#0284c7',
      contrastText: '#ffffff',
    },
    secondary: {
      main: '#8b5cf6',
      light: '#a78bfa',
      dark: '#7c3aed',
      contrastText: '#ffffff',
    },
    error: {
      main: '#ef4444',
    },
    warning: {
      main: '#f59e0b',
    },
    info: {
      main: '#3b82f6',
    },
    success: {
      main: '#10b981',
    },
    background: {
      default: '#f9fafb',
      paper: '#ffffff',
    },
  },
  typography: {
    fontFamily: [
      '-apple-system',
      'BlinkMacSystemFont',
      '"Segoe UI"',
      'Roboto',
      '"Helvetica Neue"',
      'Arial',
      'sans-serif',
    ].join(','),
    h1: {
      fontWeight: 700,
    },
    h2: {
      fontWeight: 700,
    },
    h3: {
      fontWeight: 600,
    },
    button: {
      textTransform: 'none',
      fontWeight: 600,
    },
  },
  shape: {
    borderRadius: 8,
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          padding: '10px 24px',
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            '&:hover fieldset': {
              borderColor: '#0ea5e9',
            },
          },
        },
      },
    },
  },
})
```

---

### Test Files

#### `frontend/tests/__setup__.tsx`
**Purpose**: Jest test setup

**Content**:
```typescript
import '@testing-library/jest-dom'
```

---

#### `frontend/tests/VotingForm.test.tsx`
**Purpose**: VotingForm component tests

**Content**:
```typescript
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { VotingForm } from '@/components/VotingForm'
import * as voteService from '@/services/voteService'

// Mock the vote service
jest.mock('@/services/voteService')

// Mock the useVote hook
jest.mock('@/hooks/useVote', () => ({
  useVote: () => ({
    submitVote: jest.fn(),
    isLoading: false,
    error: null,
    success: false,
  }),
}))

describe('VotingForm', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders voting form correctly', () => {
    render(<VotingForm />)
    
    expect(screen.getByLabelText(/contestant last name/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /submit vote/i })).toBeInTheDocument()
  })

  it('disables submit button when input is empty', () => {
    render(<VotingForm />)
    
    const submitButton = screen.getByRole('button', { name: /submit vote/i })
    expect(submitButton).toBeDisabled()
  })

  it('enables submit button when input has value', async () => {
    const user = userEvent.setup()
    render(<VotingForm />)
    
    const input = screen.getByLabelText(/contestant last name/i)
    const submitButton = screen.getByRole('button', { name: /submit vote/i })
    
    await user.type(input, 'Smith')
    
    expect(submitButton).not.toBeDisabled()
  })

  it('shows validation error for invalid input', async () => {
    const user = userEvent.setup()
    render(<VotingForm />)
    
    const input = screen.getByLabelText(/contestant last name/i)
    const submitButton = screen.getByRole('button', { name: /submit vote/i })
    
    await user.type(input, 'Smith@123')
    await user.click(submitButton)
    
    await waitFor(() => {
      expect(screen.getByText(/name can only contain/i)).toBeInTheDocument()
    })
  })
})
```

---

#### `frontend/tests/voteService.test.ts`
**Purpose**: Vote service tests

**Content**:
```typescript
import axios from 'axios'
import { submitVote } from '@/services/voteService'
import apiClient from '@/services/api'

jest.mock('@/services/api')

describe('voteService', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('submits vote successfully', async () => {
    const mockResponse = {
      success: true,
      message: 'Vote submitted successfully',
      contestant_last_name: 'Smith',
      timestamp: '2024-01-15T10:30:00Z',
    }

    ;(apiClient.post as jest.Mock).mockResolvedValue({
      data: mockResponse,
    })

    const result = await submitVote('Smith')

    expect(apiClient.post).toHaveBeenCalledWith('/votes', {
      contestant_last_name: 'Smith',
    })
    expect(result).toEqual(mockResponse)
  })

  it('handles API errors correctly', async () => {
    const mockError = {
      message: 'Validation error',
      response: {
        data: {
          success: false,
          error: 'Validation error',
          detail: 'Invalid input',
        },
      },
    }

    ;(apiClient.post as jest.Mock).mockRejectedValue(mockError)

    await expect(submitVote('')).rejects.toEqual(
      expect.objectContaining({
        success: false,
        error: expect.any(String),
      })
    )
  })
})
```

---

## Configuration Files

### Docker Configuration

#### `docker-compose.yml`
**Purpose**: Multi-container Docker orchestration

**Content**:
```yaml
version: "3.9"

services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: agt-voting-db
    environment:
      POSTGRES_USER: voting_user
      POSTGRES_PASSWORD: voting_password
      POSTGRES_DB: voting_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U voting_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis Cache
  redis:
    image: redis:7-alpine
    container_name: agt-voting-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Backend Service
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: agt-voting-backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://voting_user:voting_password@postgres:5432/voting_db
      REDIS_HOST: redis
      REDIS_PORT: 6379
      REDIS_DB: 0
      RATE_LIMIT_MAX_REQUESTS: 10
      RATE_LIMIT_WINDOW_SECONDS: 60
      CORS_ORIGINS: http://localhost:3000
      ENVIRONMENT: production
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - ./backend:/app
    restart: unless-stopped

  # Frontend Service
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: agt-voting-frontend
    ports:
      - "3000:3000"
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:

networks:
  default:
    name: agt-voting-network
```

---

### Environment Files

#### `backend/.env.example`
**Purpose**: Example environment variables for backend

**Content**:
```env
# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/voting_db
# For SQLite (development): DATABASE_URL=sqlite:///./voting.db

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# Rate Limiting Configuration
RATE_LIMIT_MAX_REQUESTS=10
RATE_LIMIT_WINDOW_SECONDS=60

# CORS Configuration
CORS_ORIGINS=http://localhost:3000

# Environment
ENVIRONMENT=development
```

---

#### `frontend/.env.local.example`
**Purpose**: Example environment variables for frontend

**Content**:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Documentation Files

### Root Documentation

#### `README.md` (Root)
**Purpose**: Project overview and setup instructions

**Content**:
```markdown
# America's Got Talent Voting System

A full-stack voting system for contestants built with FastAPI (Python) and Next.js (TypeScript/React).

## Features

- Simple voting interface for contestant last names
- Rate limiting to prevent abuse
- Persistent vote storage
- Real-time form validation
- Responsive design with Material-UI and TailwindCSS
- Comprehensive test coverage

## Tech Stack

### Backend
- FastAPI
- SQLAlchemy
- Redis
- PostgreSQL
- Uvicorn

### Frontend
- Next.js 14+
- TypeScript
- Material-UI
- TailwindCSS
- Axios
- Jest

## Quick Start

### Using Docker Compose (Recommended)

1. Clone the repository
2. Navigate to project root
3. Run:
```bash
docker-compose up --build
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Setup

See individual README files:
- [Backend README](./backend/README.md)
- [Frontend README](./frontend/README.md)

## Development

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development
```bash
cd frontend
npm install
npm run dev
```

## Testing

### Backend Tests
```bash
cd backend
pytest
pytest --cov=app --cov-report=html
```

### Frontend Tests
```bash
cd frontend
npm test
npm run test:coverage
```

## Project Structure

```
aitest/
├── backend/          # Python FastAPI backend
├── frontend/          # Next.js frontend
├── docs/              # Documentation
│   └── agent-logs/    # Architecture and design docs
└── docker-compose.yml # Docker orchestration
```

## Environment Variables

See `.env.example` files in backend and frontend directories for required environment variables.

## License

[Your License Here]
```

---

## Implementation Notes

### Backend Implementation Notes

1. **Database**: Uses SQLAlchemy ORM with support for PostgreSQL (production) and SQLite (development/testing)
2. **Rate Limiting**: Redis-based sliding window algorithm with fail-open behavior
3. **Error Handling**: Comprehensive error handling with standardized response formats
4. **Validation**: Multi-layer validation (Pydantic schemas + custom validators)
5. **Logging**: Structured logging throughout the application

### Frontend Implementation Notes

1. **Next.js App Router**: Uses Next.js 14+ App Router with Server Components where possible
2. **Client Components**: VotingForm is a client component for interactivity
3. **Theme Integration**: Material-UI theme with TailwindCSS for responsive utilities
4. **Error Handling**: Comprehensive error handling with user-friendly messages
5. **Type Safety**: Full TypeScript coverage with strict mode enabled

### Testing Strategy

1. **Backend**: Unit tests for services, integration tests for API endpoints, model tests
2. **Frontend**: Component tests with React Testing Library, service mock tests
3. **Coverage Goals**: Backend >80%, Frontend >70%

### Security Considerations

1. Input validation on both frontend and backend
2. Rate limiting to prevent abuse
3. SQL injection prevention via SQLAlchemy ORM
4. CORS configuration for API security
5. Error messages don't leak sensitive information

### Performance Considerations

1. Database indexes on frequently queried fields
2. Redis caching for rate limiting
3. Connection pooling for database
4. Next.js automatic code splitting
5. Optimized Docker images with multi-stage builds

---

## Summary

This design document provides complete specifications for all files needed to implement the America's Got Talent voting system. Each file includes:

- Full file path and location
- Complete content/structure
- Purpose and functionality
- Dependencies and relationships
- Implementation details

The design follows modern best practices:
- OOP principles with clear separation of concerns
- Professional code structure
- Comprehensive error handling
- Full test coverage
- Production-ready configuration

All files are ready for implementation and can be created directly from this design document.
