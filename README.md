# Hostel Management System API

A comprehensive hostel management system built with FastAPI and PostgreSQL, featuring user management, room booking, payment processing, complaint handling, and more.

## Features

### User Management
- **Multi-role system**: Super Admin, Admin, Supervisor, Student, Visitor
- **Authentication**: JWT-based authentication with refresh tokens
- **Profile management**: Complete user profile with emergency contacts

### Hostel Management
- **Hostel registration**: Complete hostel information with verification
- **Room management**: Different room types with capacity and pricing
- **Amenities tracking**: Comprehensive amenities and facilities

### Booking System
- **Room booking**: Students can search and book available rooms
- **Booking management**: Admins can manage bookings and assignments
- **Check-in/Check-out**: Track actual occupancy dates

### Payment Processing
- **Multiple fee types**: Rent, security deposit, maintenance, utilities
- **Payment tracking**: Complete payment history and status
- **Multiple payment methods**: Cash, card, UPI, net banking

### Complaint Management
- **Complaint submission**: Students can submit complaints with categories
- **Assignment system**: Supervisors can assign complaints to staff
- **Resolution tracking**: Complete complaint lifecycle management

### Notice System
- **Targeted notices**: Send notices to specific audiences
- **Urgent notifications**: Priority-based notice system
- **Read tracking**: Track who has read notices

### Attendance System
- **Daily attendance**: Track student attendance with multiple methods
- **Leave management**: Leave requests and approvals
- **Meal tracking**: Track mess attendance

### Additional Features
- **Review system**: Students can review hostels
- **Referral program**: Referral tracking and rewards
- **Mess menu**: Weekly menu management
- **Subscription management**: Service subscriptions

## Technology Stack

- **Backend**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL
- **Cache**: Redis
- **Authentication**: JWT tokens
- **Password Hashing**: bcrypt
- **Database ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Task Queue**: Celery
- **Containerization**: Docker & Docker Compose

## Project Structure

```
server/
├── app/
│   ├── api/v1/              # API endpoints
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── super_admin.py   # Super admin endpoints
│   │   ├── admin.py         # Admin endpoints
│   │   ├── supervisor.py    # Supervisor endpoints
│   │   ├── student.py       # Student endpoints
│   │   └── visitor.py       # Public endpoints
│   ├── core/                # Core functionality
│   │   ├── database.py      # Database configuration
│   │   ├── security.py      # Security utilities
│   │   ├── cache.py         # Redis cache
│   │   └── middleware.py    # Custom middleware
│   ├── models/              # Database models
│   ├── schemas/             # Pydantic schemas
│   ├── repositories/        # Data access layer
│   ├── services/            # Business logic
│   ├── utils/               # Utility functions
│   ├── integrations/        # External integrations
│   ├── tasks/               # Background tasks
│   ├── config.py            # Configuration
│   └── main.py              # Application entry point
├── alembic/                 # Database migrations
├── scripts/                 # Utility scripts
│   └── init_db.py          # Database initialization
├── requirements.txt         # Python dependencies
├── docker-compose.yml       # Docker services
├── Dockerfile              # Docker image
└── pytest.ini             # Test configuration
```

## Quick Start

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd server
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start services**
   ```bash
   docker-compose up -d
   ```

4. **Access the API**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs
   - Database: localhost:5432
   - Redis: localhost:6379

### Manual Setup

1. **Install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Setup database**
   ```bash
   # Create PostgreSQL database
   createdb hostel_management
   
   # Run migrations
   alembic upgrade head
   
   # Initialize database
   python scripts/init_db.py
   ```

3. **Start the application**
   ```bash
   uvicorn app.main:app --reload
   ```

## Default Credentials

After running the initialization script, you can login with:

**Super Admin:**
- Email: `admin@hostelmanagement.com`
- Password: `admin123`

**Sample Users (Development only):**
- Admin: `hostel.admin@example.com` / `admin123`
- Supervisor: `supervisor@example.com` / `supervisor123`
- Student: `student@example.com` / `student123`

⚠️ **Important**: Change these passwords in production!

## API Documentation

### Authentication
All endpoints (except public ones) require authentication via Bearer token:
```
Authorization: Bearer <your-jwt-token>
```

### Key Endpoints

**Authentication:**
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/refresh` - Refresh token

**Super Admin:**
- `GET /api/v1/super-admin/users` - Manage all users
- `GET /api/v1/super-admin/hostels` - Manage all hostels
- `GET /api/v1/super-admin/analytics/overview` - System analytics

**Admin:**
- `GET /api/v1/admin/hostel` - Manage hostel
- `GET /api/v1/admin/rooms` - Manage rooms
- `GET /api/v1/admin/students` - Manage students
- `GET /api/v1/admin/payments` - Manage payments

**Supervisor:**
- `GET /api/v1/supervisor/dashboard/metrics` - Dashboard metrics
- `GET /api/v1/supervisor/complaints` - Handle complaints
- `GET /api/v1/supervisor/attendance` - Manage attendance

**Student:**
- `GET /api/v1/student/hostels` - Search hostels
- `POST /api/v1/student/bookings` - Create booking
- `GET /api/v1/student/payments` - View payments
- `POST /api/v1/student/complaints` - Submit complaints

**Visitor (Public):**
- `GET /api/v1/visitor/hostels` - Browse hostels
- `GET /api/v1/visitor/cities` - Available cities
- `GET /api/v1/visitor/featured-hostels` - Featured hostels

## Database Schema

The system uses a comprehensive database schema with the following main entities:

- **BaseEntity**: Abstract base with common fields (id, type, timestamps)
- **User**: Multi-role user management
- **Hostel**: Hostel information and management
- **Room**: Room details and availability
- **Booking**: Booking lifecycle management
- **Payment**: Payment processing and tracking
- **Complaint**: Complaint handling system
- **Notice**: Notice and announcement system
- **Attendance**: Attendance tracking
- **Review**: Hostel review system
- **Referral**: Referral program
- **MessMenu**: Mess menu management
- **Subscription**: Service subscriptions

## Configuration

Key configuration options in `.env`:

```env
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/hostel_management

# Security
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379/0

# Environment
ENVIRONMENT=development
DEBUG=True
```

## Development

### Running Tests
```bash
pytest
```

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Code Quality
```bash
# Format code
black app/

# Lint code
flake8 app/

# Type checking
mypy app/
```

## Deployment

### Production Checklist

1. **Environment Variables**
   - Set `ENVIRONMENT=production`
   - Set `DEBUG=False`
   - Use strong `SECRET_KEY`
   - Configure production database

2. **Security**
   - Enable HTTPS
   - Configure CORS properly
   - Set up rate limiting
   - Use environment variables for secrets

3. **Database**
   - Use managed PostgreSQL service
   - Set up regular backups
   - Configure connection pooling

4. **Monitoring**
   - Set up logging
   - Configure health checks
   - Monitor performance metrics

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please create an issue in the repository.