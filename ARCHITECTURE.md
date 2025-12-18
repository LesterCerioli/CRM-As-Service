# Architecture Documentation

## Overview

This document provides a comprehensive overview of the CRM-As-Service microservice architecture, designed for multi-tenant automobile insurance brokerage operations.

## Architecture Pattern

### Hybrid FastAPI + Django

The system combines two Python frameworks:

- **FastAPI**: Handles the public API layer with high-performance, asynchronous request processing
- **Django**: Manages ORM, data modeling, admin utilities, and CRUD scaffolding

This hybrid approach leverages:
- FastAPI's modern async capabilities and automatic API documentation
- Django's mature ORM and admin interface
- Shared application context for consistent data access

## Multi-Tenancy Strategy

### Schema-Based Isolation

Each tenant (brokerage) operates in its own PostgreSQL schema, providing:

- **Strong Data Isolation**: Complete separation of customer data, policies, and operational records
- **Simplified Backups**: Schema-level backup and restore capabilities
- **Performance Tuning**: Independent optimization per tenant
- **Scalable Onboarding**: Easy provisioning of new brokerages

### Tenant Resolution

The system supports multiple tenant identification strategies:

1. **Subdomain**: `tenant1.crm-service.com` → `tenant1`
2. **HTTP Header**: `X-Tenant-ID: tenant-uuid`
3. **JWT Token**: Tenant ID embedded in token claims

The resolution strategy is configurable via `TENANT_RESOLUTION_STRATEGY` environment variable.

### Tenant Context Management

The `TenantContext` class manages schema switching:

```python
with TenantContext(tenant_schema):
    # All Django ORM operations use the tenant's schema
    customers = Customer.objects.all()
```

## Technology Stack

### Core Technologies

- **Python 3.12**: Latest Python version for modern language features
- **FastAPI 0.104+**: Modern, fast web framework for building APIs
- **Django 4.2+**: Full-featured web framework for ORM and admin
- **PostgreSQL 14+**: Robust relational database with schema support
- **Pydantic v2**: Data validation and serialization
- **SQLAlchemy 2.0+**: Optional advanced query patterns

### Optional Components

- **Celery + Redis**: Asynchronous background task processing
- **Docker**: Containerization for deployment
- **OAuth2 / JWT**: Authentication and authorization

## Service Responsibilities

### Core Functions

1. **Tenant Management**
   - Onboarding and schema provisioning
   - Tenant configuration and settings
   - User-tenant associations

2. **CRM Entity Management**
   - Customers (policyholders)
   - Leads (sales pipeline)
   - Vehicles
   - Insurance policies
   - Agents

3. **Workflow Automation**
   - Task management
   - Lead conversion
   - Policy lifecycle management
   - Background job processing

4. **Dashboard Engine**
   - Custom widget configuration
   - Dynamic layout management
   - Data source mapping
   - Role-based visibility

5. **Audit & Logging**
   - Activity tracking
   - Change history
   - Compliance logging

6. **External Integrations**
   - Insurance provider APIs
   - Third-party services
   - Webhook endpoints

## Database Structure

### Global Schema (public)

Contains tenant-agnostic data:

- `tenants`: Tenant metadata
- `global_users`: User accounts (extends Django auth)
- `tenant_users`: User-tenant associations
- `audit_logs`: Global audit trail

### Tenant Schemas

Each tenant has its own schema with:

- `customers`: Customer records
- `leads`: Sales leads
- `vehicles`: Vehicle information
- `policies`: Insurance policies
- `agents`: Agent profiles
- `dashboards`: Dashboard configurations
- `dashboard_widgets`: Widget instances
- `widget_configurations`: Reusable widget configs
- `notes`: General notes
- `tasks`: Workflow tasks

### Migration Strategy

- Django migrations handle schema evolution
- Raw SQL scripts provided for manual provisioning
- Tenant schema migrations run independently per tenant

## API Layer (FastAPI)

### Route Organization

```
/api/v1/
  ├── customers/     # Customer CRUD operations
  ├── leads/         # Lead management
  ├── policies/      # Policy management
  ├── dashboards/    # Dashboard configuration
  └── tenants/       # Tenant management (admin)
```

### Request Flow

1. **Request arrives** → FastAPI receives request
2. **Tenant Middleware** → Resolves tenant from request metadata
3. **Authentication** → Validates JWT token (if required)
4. **Tenant Context** → Sets database schema
5. **Route Handler** → Processes request using Django ORM
6. **Response** → Returns Pydantic-validated response

### Validation

- **Request Validation**: Pydantic schemas validate input
- **Response Validation**: Automatic serialization to Pydantic models
- **Database Validation**: Django model constraints

## Dashboard Configuration Engine

### Widget System

The dashboard engine supports:

- **Widget Types**: Chart, Table, Metric, List, Custom
- **Data Sources**: Mapped to Django ORM queries
- **Layout Management**: Grid-based positioning
- **Configuration**: JSON-based widget settings

### Widget Registration

```python
POST /api/v1/dashboards/{dashboard_id}/widgets
{
  "widget_type": "chart",
  "title": "Sales Overview",
  "data_source": {
    "model": "Policy",
    "query": {"status": "active"},
    "aggregation": "sum",
    "field": "premium_amount"
  },
  "widget_config": {
    "chart_type": "bar",
    "x_axis": "month",
    "y_axis": "premium"
  }
}
```

### Query Execution

Widgets execute tenant-scoped queries with:
- Automatic tenant filtering
- Permission-based access control
- Caching support (optional)

## Authentication & Authorization

### JWT-Based Authentication

- Access tokens contain user and tenant information
- Token expiration configurable
- Refresh token support (optional)

### Permission Model

- Role-based access control (RBAC)
- Tenant-scoped permissions
- Resource-level authorization

## Deployment & Scalability

### Containerization

- Docker images for consistent deployment
- Docker Compose for local development
- Kubernetes-ready for production

### Scaling Strategy

- **Horizontal Scaling**: Stateless API servers
- **Database Scaling**: Read replicas per tenant
- **Schema Isolation**: Independent performance tuning
- **Caching**: Redis for session and query caching

### CI/CD Pipeline

- Automated testing
- Database migration management
- Tenant provisioning automation
- Blue-green deployments

## Security Considerations

### Data Isolation

- Schema-level separation prevents data leakage
- Tenant context enforced at middleware level
- No cross-tenant queries possible

### Authentication

- JWT tokens with secure signing
- Token validation on every request
- Tenant verification in token claims

### API Security

- CORS configuration
- Rate limiting (recommended)
- Input validation and sanitization
- SQL injection prevention (Django ORM)

## Monitoring & Observability

### Logging

- Structured logging with tenant context
- Audit trail for all operations
- Error tracking and alerting

### Metrics

- Request latency
- Tenant-specific metrics
- Database query performance
- Background job status

## Future Enhancements

### Potential Additions

1. **GraphQL API**: Alternative to REST
2. **Event Sourcing**: For audit and history
3. **CQRS**: Separate read/write models
4. **Microservice Split**: Extract dashboard engine
5. **Multi-Region**: Geographic distribution
6. **Advanced Analytics**: Data warehouse integration

## Development Workflow

### Local Setup

1. Clone repository
2. Create virtual environment
3. Install dependencies
4. Configure `.env` file
5. Run migrations
6. Start development server

### Testing

- Unit tests for business logic
- Integration tests for API endpoints
- Tenant isolation tests
- Performance benchmarks

### Code Organization

```
crm_service/
  ├── api/          # FastAPI routes
  ├── core/         # Core utilities
  ├── models/       # Django models
  ├── schemas/      # Pydantic schemas
  ├── services/     # Business logic
  └── migrations/   # Database migrations
```

## Conclusion

This architecture provides a robust, scalable foundation for multi-tenant CRM operations, combining the best of FastAPI's performance with Django's ecosystem maturity. The schema-based multi-tenancy ensures strong data isolation while maintaining operational efficiency.

