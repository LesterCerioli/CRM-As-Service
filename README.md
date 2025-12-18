# CRM-As-Service: Multi-Tenant Microservice for Automobile Insurance Brokerages

A Python 3.12 microservice architecture combining **FastAPI** for high-performance API endpoints and **Django** for robust ORM, admin utilities, and data modeling. Designed specifically for multi-tenant CRM operations in the automobile insurance brokerage industry.

## 🏗️ Architecture Overview

This microservice implements a **hybrid FastAPI + Django architecture** with **schema-based multi-tenancy** in PostgreSQL. Each brokerage (tenant) operates in its own isolated database schema, ensuring strong data separation while maintaining operational efficiency.

### Key Features

- **Multi-Tenant Architecture**: Schema-based isolation per brokerage
- **Hybrid Framework**: FastAPI for API layer, Django for ORM and admin
- **Customizable Dashboards**: Dynamic widget and layout configuration engine
- **Workflow Automation**: Background task processing with Celery/Redis
- **Audit Logging**: Comprehensive activity tracking
- **External API Integration**: Ready for insurance provider integrations

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL 14+
- Redis (optional, for Celery)
- Docker & Docker Compose (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd CRM-As-Service
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database and configuration settings
   ```

5. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Provision a test tenant (optional)**
   ```bash
   python scripts/provision_tenant.py "Test Brokerage" "test" "tenant_test"
   ```

8. **Start the development server**
   ```bash
   uvicorn crm_service.main:app --reload
   ```
   
   Or using Django's runserver for admin access:
   ```bash
   python manage.py runserver
   ```

### Docker Setup

```bash
docker-compose up -d
```

## 📁 Project Structure

```
CRM-As-Service/
├── crm_service/              # Main application package
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── settings.py          # Django settings
│   ├── urls.py              # Django URL configuration
│   ├── wsgi.py              # WSGI entry point
│   │
│   ├── api/                 # FastAPI routes
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── customers.py
│   │   │   │   ├── leads.py
│   │   │   │   ├── policies.py
│   │   │   │   ├── dashboards.py
│   │   │   │   └── tenants.py
│   │   │   └── dependencies.py
│   │   └── middleware.py
│   │
│   ├── core/                # Core utilities
│   │   ├── __init__.py
│   │   ├── multi_tenancy.py # Tenant resolution middleware
│   │   ├── authentication.py
│   │   ├── permissions.py
│   │   └── exceptions.py
│   │
│   ├── models/              # Django models
│   │   ├── __init__.py
│   │   ├── tenant.py
│   │   ├── customer.py
│   │   ├── lead.py
│   │   ├── vehicle.py
│   │   ├── policy.py
│   │   ├── agent.py
│   │   └── dashboard.py
│   │
│   ├── schemas/             # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── customer.py
│   │   ├── lead.py
│   │   ├── policy.py
│   │   └── dashboard.py
│   │
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── tenant_service.py
│   │   ├── customer_service.py
│   │   └── dashboard_service.py
│   │
│   └── migrations/          # Django migrations
│
├── scripts/                 # Utility scripts
│   ├── provision_tenant.py
│   ├── sql/
│   │   ├── global_schema.sql
│   │   └── tenant_schema.sql
│   └── seed_data.py
│
├── tests/                   # Test suite
│   ├── __init__.py
│   ├── test_api/
│   ├── test_models/
│   └── test_services/
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## 🔐 Multi-Tenancy

The system uses **schema-based multi-tenancy** where each tenant (brokerage) has its own PostgreSQL schema. The tenant is identified from:

- **Subdomain**: `tenant1.crm-service.com`
- **Header**: `X-Tenant-ID: tenant-uuid`
- **JWT Token**: Tenant ID embedded in token claims

See `crm_service/core/multi_tenancy.py` for implementation details.

## 📊 API Documentation

Once the server is running, access:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Django Admin**: `http://localhost:8000/admin`

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=crm_service

# Run specific test file
pytest tests/test_multi_tenancy.py
```

## 📚 Key Concepts

### Multi-Tenancy

The system uses **schema-based multi-tenancy** where each tenant has its own PostgreSQL schema. This provides:

- **Complete data isolation** between brokerages
- **Independent scaling** per tenant
- **Simplified backups** at schema level
- **Easy tenant onboarding**

### Tenant Resolution

Tenants can be identified via:

1. **Subdomain**: `tenant1.crm-service.com`
2. **Header**: `X-Tenant-ID: tenant-uuid`
3. **JWT Token**: Tenant ID in token claims

Configure the strategy via `TENANT_RESOLUTION_STRATEGY` in `.env`.

### API Usage Example

```python
import requests

# Using subdomain
response = requests.get(
    "http://tenant1.localhost:8000/api/v1/customers",
    headers={"Authorization": "Bearer <token>"}
)

# Using header
response = requests.get(
    "http://localhost:8000/api/v1/customers",
    headers={
        "X-Tenant-ID": "tenant-uuid",
        "Authorization": "Bearer <token>"
    }
)
```

## 📝 License

[Your License Here]

## 🤝 Contributing

[Contributing Guidelines]

