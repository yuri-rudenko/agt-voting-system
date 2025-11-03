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

