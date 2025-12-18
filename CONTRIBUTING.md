# Contributing to CRM-As-Service

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

1. Fork and clone the repository
2. Create a virtual environment
3. Install dependencies: `pip install -r requirements.txt`
4. Set up your `.env` file (copy from `.env.example`)
5. Run migrations: `python manage.py migrate`
6. Start the development server: `uvicorn crm_service.main:app --reload`

## Code Style

- Follow PEP 8 for Python code
- Use Black for code formatting: `black crm_service/`
- Use type hints where appropriate
- Write docstrings for all public functions and classes

## Testing

- Write tests for new features
- Ensure all tests pass: `pytest`
- Aim for >80% code coverage

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes
3. Add/update tests
4. Update documentation if needed
5. Ensure all tests pass
6. Submit a pull request with a clear description

## Commit Messages

Use clear, descriptive commit messages:
- `feat: Add customer search functionality`
- `fix: Resolve tenant schema resolution issue`
- `docs: Update API documentation`

## Architecture Guidelines

- Keep business logic in `services/` directory
- Use Pydantic schemas for request/response validation
- Follow the multi-tenancy patterns established in `core/multi_tenancy.py`
- Ensure all database operations use `TenantContext` for tenant isolation

## Questions?

Open an issue for questions or discussions about the project.

