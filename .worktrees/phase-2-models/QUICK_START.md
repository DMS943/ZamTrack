# ZamTrack - Quick Start Guide

## ⚡ 30-Second Setup

```bash
# 1. Navigate to project
cd ZAMtrack

# 2. Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

# 3. Start everything with Docker
docker-compose up -d

# 4. Run migrations
docker-compose exec backend python manage.py migrate

# 5. Create admin user (optional)
docker-compose exec backend python manage.py createsuperuser

# 6. Access the app
# Frontend: http://localhost:5173
# API: http://localhost:8000/api
# Admin: http://localhost:8000/admin
# Docs: http://localhost:8000/api/docs/
```

## 📋 What You Get

| Component | URL | Purpose |
|-----------|-----|---------|
| Frontend | http://localhost:5173 | React app UI |
| API | http://localhost:8000/api | Backend REST API |
| Admin Panel | http://localhost:8000/admin | Django admin |
| API Docs (Swagger) | http://localhost:8000/api/docs/ | Interactive API docs |
| API Docs (ReDoc) | http://localhost:8000/api/redoc/ | Alternative API docs |

## 🛠️ Common Commands

### Backend (Python/Django)
```bash
cd backend

# Run migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Run development server (without Docker)
python manage.py runserver

# Run tests
pytest

# Run tests with coverage
pytest --cov=apps
```

### Frontend (React/TypeScript)
```bash
cd frontend

# Install dependencies
npm install

# Start development server (without Docker)
npm run dev

# Build for production
npm run build

# Run tests
npm run test
```

### Docker Commands
```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend

# Restart a service
docker-compose restart backend

# Stop and remove everything (including data)
docker-compose down -v
```

## 📁 Project Structure

```
ZAMtrack/
├── backend/          # Django REST API
├── frontend/         # React app
├── docs/            # Documentation
├── docker-compose.yml # Container orchestration
├── README.md         # Full project info
├── GETTING_STARTED.md # Detailed setup guide
└── IMPLEMENTATION_PLAN.md # Development phases
```

## ✨ Current Status

**Phase 1: ✅ Complete**
- Project foundation established
- Backend and frontend scaffolding complete
- Docker configuration ready
- CI/CD pipelines configured
- Ready for Phase 2

**Next: Phase 2** - Backend Models & Database Schema
- Shipment models
- Customer models
- Delivery models
- Database migrations
- Model tests

## 🔗 Important Links

- **Full README**: [./README.md](./README.md)
- **Setup Guide**: [./GETTING_STARTED.md](./GETTING_STARTED.md)
- **Dev Plan**: [./IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md)
- **Phase 1 Report**: [./PHASE_1_SUMMARY.md](./PHASE_1_SUMMARY.md)

## ⚙️ System Requirements

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose
- Git
- PostgreSQL 16 (optional if using Docker)

## 📞 Troubleshooting

**Ports in use?**
```bash
# macOS/Linux
lsof -i :8000
# Windows
netstat -ano | findstr :8000

# Kill process (macOS/Linux)
kill -9 <PID>
```

**Database issues?**
```bash
# Reset everything
docker-compose down -v
docker-compose up -d
docker-compose exec backend python manage.py migrate
```

**Can't connect to API?**
```bash
# Check if backend is running
curl http://localhost:8000/api/schema/

# Check CORS in backend/.env
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
```

## 🎯 Next Steps

1. **Choose your setup**:
   - Docker Compose (recommended): `docker-compose up -d`
   - Local development: Follow GETTING_STARTED.md

2. **Explore the codebase**:
   - Backend: `backend/` directory
   - Frontend: `frontend/` directory

3. **Start Phase 2**:
   - Read IMPLEMENTATION_PLAN.md Phase 2 section
   - Begin implementing Shipment models

4. **Join development**:
   - Create feature branch: `git checkout -b feature/name`
   - Write tests alongside code
   - Commit with meaningful messages
   - Create pull request for review

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| README.md | Project overview and architecture |
| GETTING_STARTED.md | Development environment setup |
| IMPLEMENTATION_PLAN.md | Phase breakdown and roadmap |
| PHASE_1_SUMMARY.md | Phase 1 completion report |
| QUICK_START.md | This quick reference |

---

**Happy coding! 🚀**

For detailed setup instructions, see [GETTING_STARTED.md](./GETTING_STARTED.md)
