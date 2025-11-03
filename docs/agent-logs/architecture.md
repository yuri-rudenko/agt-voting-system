# America's Got Talent Voting System - Architecture Document

## Project Overview

This document describes the detailed architecture for a simplified voting system for "America's Got Talent". The system allows users to vote for contestants by entering their last name through a web interface. The application follows a modern full-stack architecture with clear separation between frontend and backend services.

---

## 1. Folder Structure

### Root Level Structure
```
aitest/
├── backend/              # Python FastAPI backend service
├── frontend/             # Next.js TypeScript frontend application
├── docs/                 # Project documentation
│   └── agent-logs/       # Development logs and architecture docs
└── docker-compose.yml    # Multi-container Docker orchestration
```

### Backend Folder Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application entry point
│   ├── config.py         # Configuration management (environment variables)
│   ├── database.py       # SQLAlchemy database setup and session management
│   ├── redis_client.py   # Redis connection and utilities
│   │
│   ├── models/           # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   └── vote.py       # Vote model representing vote records
│   │
│   ├── schemas/          # Pydantic schemas for request/response validation
│   │   ├── __init__.py
│   │   ├── vote.py       # Vote request/response schemas
│   │   └── error.py      # Error response schemas
│   │
│   ├── api/              # API route handlers
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── votes.py  # Vote-related endpoints
│   │       └── stats.py  # Statistics/leaderboard endpoints (optional)
│   │
│   ├── services/         # Business logic layer
│   │   ├── __init__.py
│   │   ├── vote_service.py    # Vote processing logic
│   │   └── rate_limit_service.py  # Rate limiting using Redis
│   │
│   └── utils/            # Utility functions
│       ├── __init__.py
│       └── validators.py # Input validation utilities
│
├── tests/                # Backend test suite
│   ├── __init__.py
│   ├── conftest.py       # Pytest configuration and fixtures
│   ├── test_votes.py     # Vote endpoint tests
│   ├── test_models.py    # Model tests
│   └── test_services.py  # Service layer tests
│
├── requirements.txt      # Python dependencies
├── Dockerfile           # Backend container definition
└── README.md            # Backend setup and usage documentation
```

### Frontend Folder Structure
```
frontend/
├── public/              # Static assets
│   └── (favicons, images if needed)
│
├── src/
│   ├── app/             # Next.js 13+ App Router structure
│   │   ├── layout.tsx   # Root layout component
│   │   ├── page.tsx     # Home page with voting form
│   │   └── globals.css  # Global styles (Tailwind imports)
│   │
│   ├── components/      # React components
│   │   ├── VotingForm/  # Voting form component
│   │   │   ├── index.tsx
│   │   │   └── VotingForm.tsx
│   │   └── ui/          # Reusable UI components
│   │       ├── Button.tsx
│   │       ├── TextField.tsx
│   │       └── Alert.tsx
│   │
│   ├── services/        # API service layer
│   │   ├── api.ts       # Axios instance and base configuration
│   │   └── voteService.ts  # Vote API calls
│   │
│   ├── types/           # TypeScript type definitions
│   │   ├── vote.ts      # Vote-related types
│   │   └── api.ts       # API response types
│   │
│   ├── hooks/           # Custom React hooks
│   │   └── useVote.ts   # Vote submission hook
│   │
│   ├── utils/           # Utility functions
│   │   └── validators.ts  # Form validation helpers
│   │
│   └── theme/           # Material-UI theme configuration
│       └── theme.ts     # MUI theme setup
│
├── tests/               # Frontend test suite
│   ├── __setup__.tsx    # Jest test setup
│   ├── VotingForm.test.tsx
│   └── voteService.test.ts
│
├── jest.config.js       # Jest configuration
├── next.config.js       # Next.js configuration
├── tailwind.config.js   # Tailwind CSS configuration
├── tsconfig.json        # TypeScript configuration
├── package.json         # Node.js dependencies and scripts
├── Dockerfile           # Frontend container definition
└── README.md            # Frontend setup and usage documentation
```

---

## 2. Main Components Description

### Backend Components

#### 2.1 FastAPI Application (main.py)
The core FastAPI application that:
- Initializes the FastAPI app instance with CORS configuration
- Registers API route handlers
- Sets up middleware for request processing
- Configures startup/shutdown events for database and Redis connections
- Handles exception handling globally
- Example structure:
  ```python
  # Initializes app, includes routers, configures CORS, sets up lifecycle events
  ```

#### 2.2 Database Layer (database.py)
Responsible for:
- SQLAlchemy engine creation using connection string from config
- Database session management (sessionmaker)
- Database initialization (create tables if needed)
- Dependency injection for database sessions in route handlers

#### 2.3 Redis Client (redis_client.py)
Manages Redis connections for:
- Rate limiting: Track voting attempts per IP address or session
- Caching: Cache frequently accessed data (leaderboard, vote counts)
- Session storage: Optional session management if needed
- Provides connection pool management and error handling

#### 2.4 Vote Model (models/vote.py)
SQLAlchemy ORM model representing vote records:
- Fields:
  - `id`: Primary key (Integer, auto-increment)
  - `contestant_last_name`: String field for contestant's last name (indexed for query performance)
  - `created_at`: Timestamp of when vote was cast (DateTime, indexed)
  - `ip_address`: Optional field for rate limiting (String, nullable)
  - `user_agent`: Optional field for analytics (String, nullable)
- Relationships: None (simple table structure)
- Indexes: On `contestant_last_name` and `created_at` for query optimization

#### 2.5 Vote Schemas (schemas/vote.py)
Pydantic models for request/response validation:
- `VoteRequest`: Validates incoming vote submissions
  - `contestant_last_name`: Required string, min length 1, max length 100, trimmed and validated
- `VoteResponse`: Standardized response format
  - `success`: Boolean indicating operation success
  - `message`: String message for user feedback
  - `contestant_last_name`: Echo of submitted name
  - `timestamp`: When vote was processed
- `ErrorResponse`: Standardized error format
  - `success`: Always false
  - `error`: Error message string
  - `detail`: Optional detailed error information

#### 2.6 Vote Service (services/vote_service.py)
Business logic layer for vote processing:
- `submit_vote()`: Main method to process vote submission
  - Validates contestant last name format
  - Checks rate limiting (via rate_limit_service)
  - Creates vote record in database
  - Updates Redis cache if leaderboard is cached
  - Returns success/error response
- `validate_contestant_name()`: Validates name format (alphanumeric, hyphens, spaces allowed)
- `get_vote_statistics()`: Aggregates vote counts by contestant (optional feature)

#### 2.7 Rate Limit Service (services/rate_limit_service.py)
Prevents vote abuse using Redis:
- Implements sliding window or token bucket algorithm
- Tracks votes per IP address (or user identifier)
- Configurable limits (e.g., 10 votes per minute per IP)
- Returns rate limit status and remaining attempts
- Uses Redis TTL for automatic expiration

#### 2.8 Vote Routes (api/routes/votes.py)
API endpoint handlers:
- `POST /api/votes`: Submit a vote
  - Accepts VoteRequest schema
  - Calls vote_service.submit_vote()
  - Returns VoteResponse or ErrorResponse
  - Handles HTTP status codes (200, 400, 429, 500)
- `GET /api/votes/stats`: Get voting statistics (optional)
  - Returns aggregated vote counts
  - Can be cached in Redis for performance

#### 2.9 Configuration (config.py)
Centralized configuration management:
- Loads environment variables using pydantic-settings
- Database connection string
- Redis connection details
- Rate limiting thresholds
- CORS allowed origins
- Environment-specific settings (development, production)

### Frontend Components

#### 2.10 Next.js Application Structure
Built on Next.js 13+ App Router:
- Server-side rendering capability
- TypeScript for type safety
- File-based routing

#### 2.11 Voting Form Component (components/VotingForm/VotingForm.tsx)
Primary user interface component:
- Material-UI TextField for contestant last name input
- Material-UI Button for form submission
- Real-time input validation (shows errors before submission)
- Loading state during API call
- Success/error message display using Material-UI Alert or Snackbar
- Responsive design using Tailwind CSS classes
- Accessible form labels and error messages
- Handles form submission via useVote hook

#### 2.12 Vote Service (services/voteService.ts)
API communication layer:
- Axios instance configured with base URL from environment
- `submitVote()`: Sends POST request to `/api/votes`
- Error handling and response transformation
- Request/response interceptors for error handling
- Type-safe API calls using TypeScript interfaces

#### 2.13 useVote Hook (hooks/useVote.ts)
Custom React hook for vote submission:
- Manages vote submission state (loading, success, error)
- Handles form submission logic
- Provides submit function and state variables
- Cleans up on component unmount
- Example interface:
  ```typescript
  {
    submitVote: (lastName: string) => Promise<void>;
    isLoading: boolean;
    error: string | null;
    success: boolean;
  }
  ```

#### 2.14 Type Definitions (types/)
TypeScript interfaces for type safety:
- `VoteRequest`: Request payload structure
- `VoteResponse`: Expected API response structure
- `ApiError`: Error response structure

#### 2.15 Material-UI Theme (theme/theme.ts)
Custom theme configuration:
- Primary and secondary color scheme
- Typography settings
- Responsive breakpoints
- Component style overrides if needed

#### 2.16 API Client Configuration (services/api.ts)
Axios instance setup:
- Base URL configuration from `NEXT_PUBLIC_API_URL`
- Default headers (Content-Type: application/json)
- Request/response interceptors
- Error handling middleware
- Timeout configuration

---

## 3. Overall Scope

### 3.1 Core Features (Must Have)
1. **Vote Submission**
   - User enters contestant's last name
   - Form validation (required field, min/max length)
   - Submit vote to backend
   - Display success/error feedback
   - Vote stored in database

2. **Rate Limiting**
   - Prevent abuse through Redis-based rate limiting
   - Configurable limits (e.g., 10 votes per minute per IP)
   - Clear error messages when rate limit exceeded

3. **Data Persistence**
   - All votes stored in SQL database (SQLAlchemy)
   - Persistent storage across server restarts
   - Database migrations support (Alembic optionally)

4. **Error Handling**
   - Frontend: User-friendly error messages
   - Backend: Standardized error responses
   - Network error handling
   - Validation error display

5. **Responsive Design**
   - Mobile-first approach with Tailwind CSS
   - Material-UI components adapt to screen size
   - Accessible form inputs and buttons

### 3.2 Testing Scope
1. **Backend Tests**
   - Unit tests for vote service logic
   - API endpoint integration tests
   - Rate limiting tests
   - Database model tests
   - Test coverage goal: >80%

2. **Frontend Tests**
   - Component rendering tests (VotingForm)
   - Form validation tests
   - API service mock tests
   - User interaction tests (button clicks, input changes)
   - Test coverage goal: >70%

### 3.3 Out of Scope (Future Enhancements)
1. User authentication/authorization
2. Real-time leaderboard updates
3. Admin dashboard for vote management
4. Vote analytics and reporting
5. Multiple voting categories
6. Email notifications
7. Social media integration
8. Contestant profile pages
9. Vote history per user
10. Vote deletion or modification

---

## 4. Full API Detalisation

### 4.1 API Base Configuration
- **Base URL**: `http://localhost:8000/api` (development)
- **Content-Type**: `application/json`
- **Response Format**: JSON
- **Error Format**: Standardized error response schema

### 4.2 Endpoints

#### POST /api/votes
**Purpose**: Submit a vote for a contestant

**Request**:
- **Method**: POST
- **Headers**:
  - `Content-Type: application/json`
- **Body** (JSON):
  ```json
  {
    "contestant_last_name": "Smith"
  }
  ```
- **Validation Rules**:
  - `contestant_last_name`: Required, string, 1-100 characters, trimmed

**Response - Success (200 OK)**:
```json
{
  "success": true,
  "message": "Vote submitted successfully",
  "contestant_last_name": "Smith",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Response - Validation Error (400 Bad Request)**:
```json
{
  "success": false,
  "error": "Validation error",
  "detail": "contestant_last_name is required"
}
```

**Response - Rate Limit Exceeded (429 Too Many Requests)**:
```json
{
  "success": false,
  "error": "Rate limit exceeded",
  "detail": "Too many requests. Please try again later.",
  "retry_after": 60
}
```

**Response - Server Error (500 Internal Server Error)**:
```json
{
  "success": false,
  "error": "Internal server error",
  "detail": "An unexpected error occurred"
}
```

**Implementation Details**:
- Validates request body using Pydantic schema
- Checks rate limit via Redis (IP-based)
- Creates vote record in database
- Returns appropriate HTTP status code
- Logs errors for debugging

---

#### GET /api/votes/stats (Optional Feature)
**Purpose**: Retrieve voting statistics/leaderboard

**Request**:
- **Method**: GET
- **Headers**: None required
- **Query Parameters**: None (future: pagination, sorting)

**Response - Success (200 OK)**:
```json
{
  "success": true,
  "data": [
    {
      "contestant_last_name": "Smith",
      "vote_count": 150
    },
    {
      "contestant_last_name": "Johnson",
      "vote_count": 125
    }
  ],
  "total_votes": 275
}
```

**Response - Error (500 Internal Server Error)**:
```json
{
  "success": false,
  "error": "Failed to retrieve statistics"
}
```

**Implementation Details**:
- Aggregates vote counts from database
- Can be cached in Redis for performance
- Returns top contestants by vote count

---

### 4.3 CORS Configuration
- **Allowed Origins**: Configured per environment
  - Development: `http://localhost:3000`
  - Production: Configured domain
- **Allowed Methods**: GET, POST, OPTIONS
- **Allowed Headers**: Content-Type, Authorization (future)
- **Credentials**: Not required initially

### 4.4 API Error Handling Strategy
1. **Validation Errors (400)**: Invalid input data
2. **Rate Limit Errors (429)**: Too many requests
3. **Server Errors (500)**: Unexpected backend failures
4. **Database Errors (500)**: Connection or query failures
5. **Redis Errors**: Graceful degradation (log error, continue without cache)

---

## 5. Main Features Implementation

### 5.1 Vote Submission Flow

#### Frontend Flow:
1. **User Interaction**:
   - User navigates to homepage (`/`)
   - Sees voting form with single text input
   - Enters contestant's last name
   - Clicks submit button

2. **Form Validation**:
   - Client-side validation checks:
     - Field is not empty
     - Name length is within limits (1-100 chars)
     - Special characters handled (trimmed)
   - Real-time validation feedback shown
   - Submit button disabled if validation fails

3. **API Request**:
   - `useVote` hook calls `voteService.submitVote()`
   - Axios sends POST request to `/api/votes`
   - Loading state activated (button shows spinner)
   - Form input disabled during request

4. **Response Handling**:
   - **Success**: Display success message, clear form, show confirmation
   - **Error**: Display error message (validation, rate limit, network error)
   - Reset loading state
   - Re-enable form for next vote

#### Backend Flow:
1. **Request Reception**:
   - FastAPI receives POST request at `/api/votes`
   - Request body parsed and validated using Pydantic schema
   - Invalid data returns 400 with validation errors

2. **Rate Limiting Check**:
   - Extract client IP address from request
   - Check Redis for current rate limit status
   - If limit exceeded: Return 429 with retry information
   - If within limits: Proceed to vote processing

3. **Vote Processing**:
   - Normalize contestant last name (trim, case handling)
   - Validate name format (alphanumeric, hyphens, spaces)
   - Create database session
   - Insert vote record into database
   - Commit transaction

4. **Response Generation**:
   - Build success response with timestamp
   - Return 200 OK with VoteResponse schema
   - Log successful vote (optional)

5. **Error Handling**:
   - Database errors: Rollback transaction, return 500
   - Redis errors: Log warning, continue without caching
   - Unexpected errors: Log details, return generic 500

---

### 5.2 Rate Limiting Implementation

#### Redis-Based Sliding Window Algorithm:
1. **Key Structure**: `rate_limit:{ip_address}:votes`
2. **Storage**: Sorted set or hash in Redis
3. **Algorithm**:
   - On vote request: Check count of votes in last N seconds
   - If count < limit: Increment counter, set TTL, allow request
   - If count >= limit: Return 429 error with retry_after
4. **Configuration**:
   - Default: 10 votes per 60 seconds per IP
   - Configurable via environment variables
5. **Edge Cases**:
   - Redis unavailable: Log warning, allow vote (fail-open)
   - IP address not detectable: Use fallback identifier

---

### 5.3 Database Schema and Operations

#### Vote Table Schema:
```
Table: votes
- id: INTEGER PRIMARY KEY AUTO_INCREMENT
- contestant_last_name: VARCHAR(100) NOT NULL INDEX
- created_at: TIMESTAMP DEFAULT CURRENT_TIMESTAMP INDEX
- ip_address: VARCHAR(45) NULLABLE (for IPv6 support)
- user_agent: TEXT NULLABLE
```

#### Operations:
1. **Insert Vote**:
   - Transaction-safe insertion
   - Auto-generate ID and timestamp
   - Index on last_name for query performance

2. **Query Votes** (for stats):
   - Aggregate by contestant_last_name
   - Count votes per contestant
   - Optional: Filter by date range

---

### 5.4 Frontend-Backend Integration

#### API Client Setup:
1. **Axios Configuration**:
   - Base URL from `NEXT_PUBLIC_API_URL` environment variable
   - Default timeout: 10 seconds
   - Request interceptor: Add headers if needed
   - Response interceptor: Handle errors globally

2. **Error Handling**:
   - Network errors: Show "Connection error" message
   - 400 errors: Display validation message from API
   - 429 errors: Show rate limit message with retry suggestion
   - 500 errors: Show generic "Server error" message

3. **State Management**:
   - Local component state for form (no Redux needed)
   - React hooks for API calls
   - Simple success/error message state

---

### 5.5 Docker Containerization

#### Backend Container:
- Base image: Python 3.11-slim
- Install dependencies from requirements.txt
- Expose port 8000
- Run uvicorn server: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Environment variables for database and Redis connections

#### Frontend Container:
- Base image: Node.js 18-alpine
- Install dependencies from package.json
- Build Next.js application
- Run production server: `next start`
- Expose port 3000
- Environment variable: `NEXT_PUBLIC_API_URL`

#### Docker Compose:
- Services: backend, frontend, postgres (optional), redis
- Network configuration for inter-service communication
- Volume mounts for development (optional)
- Environment variable management

---

### 5.6 Testing Strategy

#### Backend Testing:
1. **Unit Tests**:
   - Vote service logic (name validation, processing)
   - Rate limit service (Redis interactions)
   - Schema validation

2. **Integration Tests**:
   - API endpoint tests with test database
   - Full vote submission flow
   - Rate limiting behavior
   - Error scenarios

3. **Test Fixtures**:
   - Test database setup/teardown
   - Mock Redis client
   - Sample vote data

#### Frontend Testing:
1. **Component Tests**:
   - VotingForm renders correctly
   - Form validation behavior
   - Button click handlers
   - Error message display

2. **Service Tests**:
   - API call mocking
   - Error handling
   - Request/response transformation

3. **Integration Tests**:
   - User interaction flow
   - API integration (with mock server)

---

## 6. Technology Stack Details

### Backend Stack:
- **FastAPI**: Modern Python web framework with automatic API documentation
- **Uvicorn**: ASGI server for FastAPI
- **SQLAlchemy**: ORM for database operations
- **Redis**: In-memory data store for rate limiting and caching
- **Pydantic**: Data validation using Python type annotations
- **Pytest**: Testing framework
- **Python-dotenv**: Environment variable management

### Frontend Stack:
- **Next.js 13+**: React framework with App Router
- **TypeScript**: Type-safe JavaScript
- **Material-UI (@mui/material)**: Component library
- **Emotion (@emotion/react, @emotion/styled)**: CSS-in-JS styling (used by MUI)
- **Tailwind CSS**: Utility-first CSS framework for responsive design
- **Axios**: HTTP client for API calls
- **Jest**: Testing framework
- **React Testing Library**: Component testing utilities

---

## 7. Security Considerations

1. **Input Validation**: Both frontend and backend validate all inputs
2. **Rate Limiting**: Prevents abuse and DDoS attacks
3. **SQL Injection Prevention**: SQLAlchemy parameterized queries
4. **CORS Configuration**: Restrictive CORS policy
5. **Error Messages**: Generic error messages to avoid information leakage
6. **IP-based Tracking**: Basic rate limiting (can be enhanced with authentication)

---

## 8. Performance Considerations

1. **Database Indexing**: Indexes on frequently queried fields
2. **Redis Caching**: Cache leaderboard/stats if implemented
3. **Connection Pooling**: SQLAlchemy connection pool configuration
4. **Frontend Optimization**: Next.js automatic code splitting
5. **API Response Time**: Target <200ms for vote submission

---

## 9. Development Workflow

1. **Local Development**:
   - Backend: Run uvicorn with hot reload
   - Frontend: Next.js development server with hot reload
   - Redis: Local Redis instance or Docker container
   - Database: Local PostgreSQL or SQLite for development

2. **Docker Development**:
   - Use docker-compose for full stack
   - Environment-specific configurations
   - Volume mounts for code changes

3. **Testing**:
   - Run backend tests: `pytest`
   - Run frontend tests: `npm test`
   - Integration tests with Docker Compose

---

## 10. Deployment Considerations

1. **Environment Variables**: Secure management of secrets
2. **Database**: Production-ready database (PostgreSQL recommended)
3. **Redis**: Managed Redis service or container
4. **Frontend Build**: Optimized Next.js production build
5. **Monitoring**: Logging and error tracking setup
6. **Scaling**: Horizontal scaling considerations for backend

---

This architecture provides a solid foundation for implementing the voting system with clear separation of concerns, modern best practices, and scalability in mind. Each component is designed to be independently testable and maintainable.
