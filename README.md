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
docker-compose exec backend pytest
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
├── frontend/         # Next.js frontend
├── docs/             # Documentation
│   └── agent-logs/   # Architecture and design docs
└── docker-compose.yml # Docker orchestration
```

## Environment Variables

See `.env.example` files in backend and frontend directories for required environment variables.

## License

[Your License Here]

