# Quick Start Guide

This guide will help you get the CRM-As-Service microservice up and running quickly.

## Prerequisites

- Python 3.12+
- PostgreSQL 14+
- Redis (optional, for Celery)
- Docker & Docker Compose (optional)

## Option 1: Docker Setup (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd CRM-As-Service
   ```

2. **Start services**
   ```bash
   docker-compose up -d
   ```

3. **Run migrations**
   ```bash
   docker-compose exec web python manage.py migrate
   ```

4. **Create superuser**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

5. **Access the service**
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Django Admin: http://localhost:8000/admin

## Option 2: Local Development

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up PostgreSQL database**
   ```bash
   createdb crm_service
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start the server**
   ```bash
   uvicorn crm_service.main:app --reload
   ```

## Creating Your First Tenant

1. **Using the API**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/tenants" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer <token>" \
     -d '{
       "name": "Acme Insurance",
       "subdomain": "acme",
       "schema_name": "tenant_acme"
     }'
   ```

2. **Using the script**
   ```bash
   python scripts/provision_tenant.py "Acme Insurance" "acme" "tenant_acme"
   ```

## Testing the API

1. **Access Swagger UI**
   - Navigate to http://localhost:8000/docs
   - Explore available endpoints
   - Test API calls directly from the browser

2. **Create a customer (example)**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/customers" \
     -H "Content-Type: application/json" \
     -H "X-Tenant-ID: tenant_acme" \
     -H "Authorization: Bearer <token>" \
     -d '{
       "first_name": "John",
       "last_name": "Doe",
       "email": "john.doe@example.com",
       "phone": "+1234567890"
     }'
   ```

## Next Steps

- Read the [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architecture information
- Check [README.md](README.md) for more documentation
- Review [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines

## Troubleshooting

### Database Connection Issues

- Verify PostgreSQL is running
- Check database credentials in `.env`
- Ensure database exists: `createdb crm_service`

### Tenant Resolution Issues

- Verify `TENANT_RESOLUTION_STRATEGY` in `.env`
- Check tenant exists in database
- Ensure tenant schema is provisioned

### Migration Issues

- Run `python manage.py makemigrations` if models changed
- Run `python manage.py migrate` to apply migrations
- Check Django logs for specific errors

## Support

For issues or questions, please open an issue on GitHub.

