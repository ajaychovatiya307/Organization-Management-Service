# Organization Management Service

A multi-tenant backend service built with FastAPI and MongoDB that supports creating and managing organizations with dynamic collection creation.

## 🚀 Features

- **Multi-tenant Architecture**: Each organization gets its own MongoDB collection
- **Dynamic Collection Management**: Automatic creation and management of organization-specific collections
- **JWT Authentication**: Secure admin authentication with JWT tokens
- **RESTful API**: Clean and well-documented REST API endpoints
- **Password Security**: Bcrypt password hashing
- **Comprehensive Testing**: Unit tests for all major functionalities
- **Class-based Design**: Modular and maintainable code structure

## 📋 Requirements

- Python 3.9+
- MongoDB 4.4+
- pip (Python package manager)

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd organization-management-service
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up MongoDB

**Option A: Using Docker**
```bash
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

**Option B: Local Installation**
- Install MongoDB from [official website](https://www.mongodb.com/try/download/community)
- Start MongoDB service

### 5. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` file and update the following:
```env
MONGODB_URL=mongodb://localhost:27017
MASTER_DB_NAME=organization_master
JWT_SECRET_KEY=your-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Important**: Change `JWT_SECRET_KEY` to a secure random string in production!

## 🏃 Running the Application

### Development Mode

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at: `http://localhost:8000`

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📚 API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 API Endpoints

### Health Check

```http
GET /
GET /health
```

### Organization Management

#### Create Organization
```http
POST /org/create
Content-Type: application/json

{
  "organization_name": "acme_corp",
  "email": "admin@acme.com",
  "password": "securepassword123"
}
```

**Response (201 Created)**:
```json
{
  "message": "Organization created successfully",
  "organization": {
    "organization_id": "507f1f77bcf86cd799439011",
    "organization_name": "acme_corp",
    "collection_name": "org_acme_corp",
    "admin_email": "admin@acme.com",
    "created_at": "2024-01-01T00:00:00",
    "updated_at": null
  }
}
```

#### Get Organization
```http
GET /org/get?organization_name=acme_corp
```

**Response (200 OK)**:
```json
{
  "organization_id": "507f1f77bcf86cd799439011",
  "organization_name": "acme_corp",
  "collection_name": "org_acme_corp",
  "admin_email": "admin@acme.com",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": null
}
```

#### Update Organization
```http
PUT /org/update
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "organization_name": "acme_corp",
  "new_organization_name": "acme_corporation"
}
```

**Response (200 OK)**:
```json
{
  "organization_id": "507f1f77bcf86cd799439011",
  "organization_name": "acme_corporation",
  "collection_name": "org_acme_corporation",
  "admin_email": "admin@acme.com",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-02T00:00:00"
}
```

#### Delete Organization
```http
DELETE /org/delete
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "organization_name": "acme_corp"
}
```

**Response (200 OK)**:
```json
{
  "message": "Organization 'acme_corp' deleted successfully"
}
```

### Authentication

#### Admin Login
```http
POST /admin/login
Content-Type: application/json

{
  "email": "admin@acme.com",
  "password": "securepassword123"
}
```

**Response (200 OK)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "organization_name": "acme_corp",
  "admin_email": "admin@acme.com"
}
```

## 🧪 Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_organization.py

# Run with verbose output
pytest -v
```

## 📁 Project Structure

```
organization-management-service/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Configuration management
│   ├── database.py                # MongoDB connection
│   ├── models/
│   │   ├── __init__.py
│   │   ├── organization.py        # Organization model
│   │   └── admin.py               # Admin model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── organization.py        # Organization schemas
│   │   └── auth.py                # Authentication schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── organization_service.py # Organization business logic
│   │   ├── auth_service.py        # Authentication logic
│   │   └── database_service.py    # Database operations
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── organization.py        # Organization endpoints
│   │   └── auth.py                # Authentication endpoints
│   └── utils/
│       ├── __init__.py
│       ├── security.py            # Security utilities
│       └── dependencies.py        # FastAPI dependencies
├── tests/
│   ├── __init__.py
│   ├── test_organization.py
│   └── test_auth.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── DESIGN_NOTES.md
└── architecture_diagram.png
```

## 🔒 Security Considerations

1. **Password Hashing**: All passwords are hashed using bcrypt
2. **JWT Tokens**: Secure token-based authentication
3. **Environment Variables**: Sensitive data stored in environment variables
4. **Input Validation**: Pydantic schemas validate all inputs
5. **CORS**: Configure allowed origins in production

## 🚀 Deployment

### Using Docker

Create a `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t org-management-service .
docker run -p 8000:8000 --env-file .env org-management-service
```

### Using Docker Compose

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  mongodb:
    image: mongo:latest
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db

  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://mongodb:27017
    depends_on:
      - mongodb

volumes:
  mongodb_data:
```

Run:
```bash
docker-compose up
```

## 📊 Database Schema

### Master Database Collections

**organizations**:
```json
{
  "_id": ObjectId,
  "organization_name": "string (unique)",
  "collection_name": "org_<organization_name>",
  "admin_id": ObjectId,
  "created_at": ISODate,
  "updated_at": ISODate
}
```

**admins**:
```json
{
  "_id": ObjectId,
  "email": "string (unique)",
  "hashed_password": "string",
  "organization_id": ObjectId,
  "created_at": ISODate
}
```

### Dynamic Organization Collections

Each organization gets a collection named `org_<organization_name>` for storing organization-specific data.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 👥 Authors

- Your Name - Backend Intern Assignment

## 📞 Support

For questions or issues, please open an issue on GitHub.

## 🔗 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [JWT Documentation](https://jwt.io/)
