
import pytest
from crm_service.core.multi_tenancy import TenantResolver, get_tenant_schema


def test_tenant_resolver_from_subdomain():
    
    resolver = TenantResolver()
        
    assert resolver.from_subdomain("tenant1.crm-service.com") == "tenant1"
    assert resolver.from_subdomain("acme.crm-service.com") == "acme"
        
    assert resolver.from_subdomain("crm-service.com") is None
    assert resolver.from_subdomain("localhost") is None


def test_tenant_resolver_from_header():
    
    resolver = TenantResolver()
    
    headers = {"x-tenant-id": "tenant-123"}
    assert resolver.from_header(headers) == "tenant-123"
    
    headers = {"X-Tenant-ID": "tenant-456"}
    assert resolver.from_header(headers) == "tenant-456"
    
    headers = {}
    assert resolver.from_header(headers) is None


def test_tenant_resolver_from_token():
    
    resolver = TenantResolver()
    
    token_payload = {"tenant_id": "tenant-789", "sub": "user-123"}
    assert resolver.from_token(token_payload) == "tenant-789"
    
    token_payload = {}
    assert resolver.from_token(token_payload) is None


def test_get_tenant_schema():
        
    schema = get_tenant_schema("550e8400-e29b-41d4-a716-446655440000")
    assert schema.startswith("tenant_")
        
    schema = get_tenant_schema("acme-brokerage")
    assert schema.startswith("tenant_")

