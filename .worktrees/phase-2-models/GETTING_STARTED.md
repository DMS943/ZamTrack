# Getting Started with ZamTrack Development

Welcome to ZamTrack! This guide will help you set up the development environment.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **Node.js 20+** - [Download](https://nodejs.org/)
- **Docker & Docker Compose** - [Download](https://www.docker.com/products/docker-desktop)
- **Git** - [Download](https://git-scm.com/)
- **PostgreSQL 16** (if running locally without Docker)
- **Code Editor** - VS Code recommended

### Verify Installations

```bash
python --version    # Should be 3.11+
node --version      # Should be 20+
npm --version       # Should be 10+
docker --version    # Should be 24+
git --version       # Should be 2.40+
```

## Quick Start with Docker Compose

This is the **recommended** way to get started as it sets up everything automatically.

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ZAMtrack
```

### 2. Create Environment Files

```bash
# Copy backend environment template
cp backend/.env.example backend/.env

# Copy frontend environment template
cp frontend/.env.example frontend/.env.local
```

### 3. Configure Environment (Optional)

Edit `backend/.env` if needed. Default values should work for local development:

```bash
DEBUG=True
SECRET_KEY=django-insecure-change-this-in-production
DB_NAME=zamtrack_db
DB_USER=zamtrack_user
DB_PASSWORD=your-secure-password-here
```

### 4. Build and Start Services

```bash
# Build containers
docker-compose build

# Start all services
docker-compose up -d

# Check status
docker-compose ps
```

### 5. Run Database Migrations

```bash
# Run migrations
docker-compose exec backend python manage.py migrate

# Create a superuser for admin access
docker-compose exec backend python manage.py createsuperuser
```

### 6. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000/api
- **Admin Panel**: http://localhost:8000/admin
- **API Documentation**: http://localhost:8000/api/docs/
- **Alternative API Docs**: http://localhost:8000/api/redoc/

### 7. Load Sample Data (Optional)

```bash
# Create sample customers and shipments
docker-compose exec backend python manage.py shell
# Then run sample data creation script (to be implemented in Phase 2)
```

## Local Development Setup (Without Docker)

### Backend Setup

#### 1. Navigate to Backend Directory

```bash
cd backend
```

#### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your database credentials
```

#### 5. Set Up Database

If using PostgreSQL locally:

```bash
# Create database
createdb zamtrack_db -U zamtrack_user

# Or on Windows (if PostgreSQL is installed):
psql -U postgres -c "CREATE DATABASE zamtrack_db;"
psql -U postgres -c "CREATE USER zamtrack_user WITH PASSWORD 'your-password';"
psql -U postgres -c "ALTER ROLE zamtrack_user SET client_encoding TO 'utf8';"
psql -U postgres -c "ALTER ROLE zamtrack_user SET default_transaction_isolation TO 'read committed';"
psql -U postgres -c "ALTER ROLE zamtrack_user SET default_transaction_deferrable TO 'on';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE zamtrack_db TO zamtrack_user;"
```

#### 6. Run Migrations

```bash
python manage.py migrate
```

#### 7. Create Superuser

```bash
python manage.py createsuperuser
```

#### 8. Start Development Server

```bash
python manage.py runserver
```

Backend will be available at: http://localhost:8000

### Frontend Setup

#### 1. Navigate to Frontend Directory

```bash
cd frontend
```

#### 2. Install Dependencies

```bash
npm install
```

#### 3. Configure Environment

```bash
cp .env.example .env.local
# Edit VITE_API_URL=http://localhost:8000/api
```

#### 4. Start Development Server

```bash
npm run dev
```

Frontend will be available at: http://localhost:5173

## Development Workflow

### Common Commands

#### Backend

```bash
# Run migrations
python manage.py migrate

# Create migrations
python manage.py makemigrations

# Run tests
pytest

# Run tests with coverage
pytest --cov=apps

# Run tests for specific app
pytest apps/core/

# Format code with Black
black apps/

# Sort imports with isort
isort apps/

# Lint with Flake8
flake8 apps/

# Access Django shell
python manage.py shell

# Run admin panel
# Visit http://localhost:8000/admin
```

#### Frontend

```bash
# Run development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run tests
npm run test

# Run tests with coverage
npm run test:coverage

# Lint code
npm run lint

# Type check
npm run type-check
```

### Docker Compose Commands

```bash
# Start all services
docker-compose up

# Start in background
docker-compose up -d

# Stop all services
docker-compose down

# Stop and remove data
docker-compose down -v

# View logs
docker-compose logs

# View logs for specific service
docker-compose logs backend
docker-compose logs frontend

# Execute command in container
docker-compose exec backend python manage.py shell

# Rebuild specific service
docker-compose build backend

# Restart service
docker-compose restart backend
```

## Troubleshooting

### "Port Already in Use"

If port 8000, 5173, or 5432 is already in use:

```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Or use different port in docker-compose.yml
```

### Database Connection Errors

```bash
# Check if PostgreSQL is running
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d

# Verify database
docker-compose exec postgres psql -U zamtrack_user -d zamtrack_db -c "\dt"
```

### Frontend Can't Connect to API

```bash
# Check backend is running
curl http://localhost:8000/api/schema/

# Check CORS configuration in backend/.env
# Ensure CORS_ALLOWED_ORIGINS includes http://localhost:5173

# Check frontend .env.local
# VITE_API_URL should be http://localhost:8000/api
```

### Python Virtual Environment Issues

```bash
# Remove and recreate venv
rm -rf venv  # macOS/Linux
rmdir venv /s  # Windows

# Recreate from scratch
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## Project Structure Overview

```
ZAMtrack/
├── backend/              # Django backend
│   ├── config/          # Settings and configuration
│   ├── apps/            # Feature modules
│   │   ├── core/        # Auth, users, permissions
│   │   ├── shipments/   # Shipment management
│   │   ├── deliveries/  # Delivery operations
│   │   ├── customers/   # Customer management
│   │   ├── tracking/    # Public tracking
│   │   └── reports/     # Analytics
│   ├── manage.py        # Django CLI
│   ├── requirements.txt # Dependencies
│   ├── Dockerfile       # Backend container
│   └── .env.example     # Environment template
│
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # Reusable components
│   │   ├── pages/       # Page components
│   │   ├── utils/       # Utilities
│   │   ├── hooks/       # Custom hooks
│   │   ├── store/       # Zustand stores
│   │   ├── types/       # TypeScript types
│   │   └── App.tsx      # Root component
│   ├── index.html       # HTML entry
│   ├── vite.config.ts   # Vite configuration
│   ├── package.json     # Dependencies
│   ├── Dockerfile       # Frontend container
│   └── .env.example     # Environment template
│
├── .github/
│   └── workflows/       # GitHub Actions CI/CD
│
├── docs/                # Documentation
├── docker-compose.yml   # Multi-container setup
├── README.md            # Project overview
├── GETTING_STARTED.md   # This file
└── IMPLEMENTATION_PLAN.md  # Development phases
```

## Git Workflow

### Creating a Feature Branch

```bash
# Update main branch
git checkout main
git pull origin main

# Create feature branch
git checkout -b feature/my-feature-name

# Make changes and commit
git add .
git commit -m "feat: add shipment creation"

# Push branch
git push origin feature/my-feature-name

# Create pull request on GitHub
```

### Commit Message Convention

```
feat: add new feature
fix: fix a bug
docs: update documentation
style: formatting changes
refactor: code refactoring
test: add tests
chore: maintenance tasks
```

## Running Tests

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage report
pytest --cov=apps --cov-report=html

# Run specific test file
pytest apps/core/tests/test_models.py

# Run specific test
pytest apps/core/tests/test_models.py::TestUserModel

# Run tests in verbose mode
pytest -v
```

### Frontend Tests

```bash
cd frontend

# Run all tests
npm run test

# Run with UI
npm run test:ui

# Run with coverage
npm run test:coverage

# Watch mode
npm run test -- --watch
```

## Environment Variables Reference

### Backend (.env)

```
DEBUG=True/False                          # Django debug mode
SECRET_KEY=your-secret-key               # Django secret key
DB_ENGINE=django.db.backends.postgresql  # Database backend
DB_NAME=zamtrack_db                      # Database name
DB_USER=zamtrack_user                    # Database user
DB_PASSWORD=password                     # Database password
DB_HOST=localhost/postgres               # Database host
DB_PORT=5432                             # Database port
TIME_ZONE=Africa/Lusaka                  # Timezone
JWT_SECRET_KEY=jwt-secret                # JWT secret
CORS_ALLOWED_ORIGINS=localhost:5173      # CORS origins
```

### Frontend (.env.local)

```
VITE_API_URL=http://localhost:8000/api   # Backend API URL
VITE_API_TIMEOUT=30000                   # API timeout in ms
VITE_TIMEZONE=Africa/Lusaka              # Timezone
VITE_ENABLE_DEBUG=false                  # Debug mode
```

## Useful Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [React Documentation](https://react.dev/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [Docker Documentation](https://docs.docker.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

## Next Steps

1. **Set up development environment** (you're here!)
2. **Review the README** for project overview
3. **Read IMPLEMENTATION_PLAN.md** for development phases
4. **Start Phase 2** - Backend models and database schema
5. **Join development** - Pick a task from the implementation plan

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review documentation in `/docs` folder
3. Check GitHub issues for similar problems
4. Create a new issue with detailed description

Happy coding! 🚀
