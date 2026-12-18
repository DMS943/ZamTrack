# ZamTrack - Logistics & Delivery Management Platform

A production-minded MVP web application for logistics and delivery management, designed for small and medium-sized logistics businesses in Zambia.

**Demo:** [Coming soon]  
**Documentation:** [./docs](./docs)  
**API Docs:** Available at `/api/docs/` when running locally  

## 🎯 Project Overview

ZamTrack enables logistics businesses to:
- Manage customers and shipments
- Assign deliveries to operators
- Track real-time delivery status
- Generate operational reports
- Provide customers with public tracking

Built as a portfolio project demonstrating full-stack software engineering, cloud-native design, and production practices.

## ✨ Core Features (MVP)

### Authentication & Authorization
- Secure user registration and login
- Role-based access control (Admin, Operations Manager, Delivery Operator, Customer)
- JWT token-based authentication
- Protected endpoints and routes

### Shipment Management
- Create and manage shipments
- Generate unique tracking references
- Assign delivery operators
- Track shipment status transitions
- Search, filter, sort, and paginate records

### Delivery Operations
- Assign shipments to operators
- Real-time status updates
- Proof-of-delivery capture
- Complete audit trail of all changes

### Public Tracking
- Public-facing tracking page
- Customers track using reference number
- View status history without authentication
- Privacy-respecting design (no sensitive data exposed)

### Dashboard & Reporting
- Real-time operational metrics
- Delivery performance statistics
- Delayed shipment tracking
- CSV export for reports

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│   React Frontend (TypeScript + Tailwind)│
│        Vite | Component-based           │
└────────────────┬────────────────────────┘
                 │ REST API (JSON)
┌─────────────────┴────────────────────────┐
│   Django REST Framework Backend          │
│   Modular Apps | JWT Auth | CORS         │
└────────────────┬────────────────────────┘
                 │ SQL
┌─────────────────┴────────────────────────┐
│   PostgreSQL Database                    │
│   Relational schema | Audit trail        │
└──────────────────────────────────────────┘
```

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS |
| **Backend** | Django 4.2, Django REST Framework, Python 3.11 |
| **Database** | PostgreSQL 16 |
| **Auth** | JWT (djangorestframework-simplejwt) |
| **API Docs** | drf-spectacular (OpenAPI/Swagger) |
| **Testing** | Pytest, Vitest, React Testing Library |
| **DevOps** | Docker, Docker Compose, GitHub Actions |
| **Deployment** | AWS (future phase) |

## 📋 Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- **Docker & Docker Compose** (for containerized setup)
- **PostgreSQL 16** (or use Docker)
- **Git**

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd ZAMtrack

# Create environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

# Update .env files with your configuration
# Example backend/.env:
# DEBUG=True
# SECRET_KEY=your-secret-key
# DB_NAME=zamtrack_db
# DB_USER=zamtrack_user
# DB_PASSWORD=your-secure-password

# Build and start services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser (optional)
docker-compose exec backend python manage.py createsuperuser

# Access the application
# Frontend: http://localhost:5173
# API: http://localhost:8000/api
# Admin: http://localhost:8000/admin
# API Docs: http://localhost:8000/api/docs/
```

### Option 2: Local Development

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file
cp .env.example .env.local
# Edit VITE_API_URL=http://localhost:8000/api

# Start development server
npm run dev
```

## 📚 API Documentation

### Interactive API Documentation

Once the backend is running, access:
- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

### Core Endpoints

#### Authentication
```
POST   /api/auth/register          - Register new user
POST   /api/auth/login             - Login and get token
POST   /api/auth/logout            - Logout
GET    /api/auth/me                - Get current user
POST   /api/auth/refresh           - Refresh token
```

#### Shipments
```
GET    /api/shipments/             - List shipments (paginated)
POST   /api/shipments/             - Create shipment
GET    /api/shipments/{id}/        - Retrieve shipment
PUT    /api/shipments/{id}/        - Update shipment
DELETE /api/shipments/{id}/        - Cancel shipment
POST   /api/shipments/{id}/status/ - Update status
```

#### Public Tracking
```
GET    /api/tracking/{reference}/  - Get shipment by tracking reference
GET    /api/tracking/{reference}/history/ - Get status history
```

#### Deliveries
```
GET    /api/deliveries/            - List assigned deliveries
POST   /api/deliveries/{id}/status/ - Update delivery status
POST   /api/deliveries/{id}/proof/ - Upload proof of delivery
```

#### Customers
```
GET    /api/customers/             - List customers
POST   /api/customers/             - Create customer
GET    /api/customers/{id}/shipments/ - Customer shipment history
```

#### Reports
```
GET    /api/reports/dashboard/     - Dashboard metrics
GET    /api/reports/performance/   - Operator performance
GET    /api/reports/export/        - Export to CSV
```

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=apps

# Run specific test file
pytest apps/shipments/tests/test_models.py

# Run with verbose output
pytest -v
```

### Frontend Tests

```bash
cd frontend

# Run tests
npm run test

# Run with coverage
npm run test:coverage

# Run with UI
npm run test:ui
```

## 🐳 Docker Development

### Build Images Locally

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build backend
docker-compose build frontend
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Database Shell

```bash
# Access PostgreSQL
docker-compose exec postgres psql -U zamtrack_user -d zamtrack_db

# Common commands:
\dt                    - List tables
\d shipments_shipment  - Describe table
SELECT * FROM users;   - Query
```

### Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend

# Stop and remove
docker-compose down

# Stop and remove everything (including volumes)
docker-compose down -v
```

## 📁 Project Structure

```
ZAMtrack/
├── backend/
│   ├── config/                 # Django project settings
│   │   ├── settings/
│   │   │   ├── base.py        # Base configuration
│   │   │   ├── development.py # Development settings
│   │   │   └── production.py  # Production settings
│   │   ├── urls.py            # Main URL router
│   │   └── wsgi.py            # WSGI entry point
│   ├── apps/                   # Modular Django applications
│   │   ├── core/              # Authentication, users, permissions
│   │   ├── shipments/         # Shipment management
│   │   ├── deliveries/        # Delivery operations
│   │   ├── customers/         # Customer management
│   │   ├── tracking/          # Public tracking
│   │   └── reports/           # Analytics and reporting
│   ├── manage.py              # Django management script
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile             # Container image
│   └── .env.example           # Environment template
│
├── frontend/
│   ├── src/
│   │   ├── components/        # Reusable React components
│   │   ├── pages/             # Page-level components
│   │   ├── utils/             # Utility functions
│   │   ├── hooks/             # Custom React hooks
│   │   ├── store/             # State management (Zustand)
│   │   ├── types/             # TypeScript interfaces
│   │   ├── App.tsx            # Main app component
│   │   └── main.tsx           # Entry point
│   ├── public/                # Static assets
│   ├── index.html             # HTML template
│   ├── vite.config.ts         # Vite configuration
│   ├── tailwind.config.js     # Tailwind configuration
│   ├── tsconfig.json          # TypeScript configuration
│   ├── package.json           # Dependencies
│   ├── Dockerfile             # Container image
│   └── .env.example           # Environment template
│
├── .github/
│   └── workflows/             # GitHub Actions CI/CD
│       ├── tests.yml          # Test pipeline
│       └── docker-build.yml   # Docker build pipeline
│
├── docs/                      # Project documentation
├── docker-compose.yml         # Multi-container orchestration
├── README.md                  # This file
└── .gitignore                 # Git ignore rules
```

## 🔐 Security

### Authentication
- Passwords hashed with Django's PBKDF2
- JWT tokens with configurable expiration
- Secure token refresh mechanism
- CSRF protection enabled

### Authorization
- Role-based access control (RBAC)
- Object-level permissions
- Endpoint-level protection
- Audit logging of all actions

### Best Practices
- No hardcoded secrets (use environment variables)
- CORS properly configured
- SQL injection prevention (ORM usage)
- XSS protection (Content Security Policy)
- HTTPS redirect in production
- Secure headers configured

## 🌍 Zambian Context

- **Timezone**: Africa/Lusaka (default)
- **Currency**: Zambian Kwacha (ZMW)
- **Phone Format**: Supports +260xxxxxxxxx and 09xxxxxxxxx
- **Locations**: Support for Zambian provinces and districts
- **No External Dependencies**: Designed without relying on external map or SMS services

## 📊 Database Schema

### Core Models

**Users** - Authentication and authorization
- `id` (UUID)
- `email` (unique)
- `password_hash`
- `role` (Admin, Operations Manager, Delivery Operator)

**Customers** - Business customers
- `id` (UUID)
- `name`, `phone`, `email`, `address`
- `city`, `district`, `province`

**Shipments** - Core entity
- `id` (UUID)
- `tracking_reference` (unique, non-sequential)
- `customer_id` (FK)
- `sender/recipient` details
- `origin`, `destination`
- `status` (state machine)
- `expected_delivery_date`

**DeliveryAssignments** - Operator assignments
- `id` (UUID)
- `shipment_id` (FK)
- `operator_id` (FK to User)

**ShipmentEvents** - Status change history
- `id` (UUID)
- `shipment_id` (FK)
- `event_type`
- `timestamp`
- Complete audit trail

**ProofOfDelivery** - Delivery completion
- `id` (UUID)
- `shipment_id` (FK)
- `signature_data`
- `recipient_name`
- `notes`

**AuditLog** - System audit trail
- Entity tracking
- User and timestamp
- JSON change log

## 🔄 Shipment Status Flow

```
PENDING → CONFIRMED → PICKED_UP → IN_TRANSIT → OUT_FOR_DELIVERY → DELIVERED
              ↓                                                        
           CANCELLED                                        DELAYED
```

Transitions are validated to prevent invalid state changes.

## 📝 Development Workflow

1. **Create a feature branch**: `git checkout -b feature/my-feature`
2. **Make changes** and test locally
3. **Write tests** for new functionality
4. **Commit with meaningful messages**: `git commit -m "feat: add shipment tracking"`
5. **Push and create a pull request**
6. **GitHub Actions** runs tests automatically
7. **Code review** before merge
8. **Merge to main** and deploy

### Git Conventions

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation
- `style:` - Formatting
- `refactor:` - Code restructuring
- `test:` - Tests
- `chore:` - Maintenance

## 🚢 Deployment

### Development
```bash
docker-compose up -d
# Accesses: http://localhost:5173 (frontend), http://localhost:8000 (backend)
```

### Production (AWS - Future Phase)
- Terraform infrastructure as code
- RDS for PostgreSQL
- ECS for container orchestration
- CloudFront for CDN
- S3 for static/media storage
- RDS backups and disaster recovery

## 📖 Additional Documentation

- [API Documentation](./docs/API.md)
- [Architecture Decision Records](./docs/ADR/)
- [Database Schema](./docs/DATABASE.md)
- [Deployment Guide](./docs/DEPLOYMENT.md)
- [Contributing Guidelines](./docs/CONTRIBUTING.md)

## 🐛 Known Issues & Limitations

- MVP scope: Advanced features (map integration, SMS notifications) are planned for future phases
- No external API integrations in MVP
- Notifications use email backend (can be configured)
- File uploads limited to proof-of-delivery

## 📈 Roadmap

### Phase 2
- [ ] SMS notifications
- [ ] Map integration for delivery tracking
- [ ] Mobile app

### Phase 3
- [ ] Advanced analytics
- [ ] AI-based route optimization
- [ ] Integration with payment gateways

### Phase 4
- [ ] Multi-tenant architecture
- [ ] White-label platform
- [ ] Advanced reporting engine

## 👥 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](./docs/CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 📧 Contact

For questions or support, please reach out to: dev@zamtrack.local

---

**Built with ❤️ for Zambian logistics businesses**
