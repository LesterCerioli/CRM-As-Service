
import os
from typing import Optional
from django.db import connection
from django.conf import settings


class TenantContext:
    """Context manager for tenant schema switching"""
    
    def __init__(self, tenant_schema: str):
        self.tenant_schema = tenant_schema
        self.original_schema = None
    
    def __enter__(self):
        """Set the search path to tenant schema"""
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_schema()")
            self.original_schema = cursor.fetchone()[0]
            cursor.execute(f"SET search_path TO {self.tenant_schema}, public")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Restore original search path"""
        if self.original_schema:
            with connection.cursor() as cursor:
                cursor.execute(f"SET search_path TO {self.original_schema}, public")


class TenantResolver:
    """Resolves tenant from request metadata"""
    
    @staticmethod
    def from_subdomain(host: str) -> Optional[str]:
        """
        Extract tenant from subdomain
        Example: tenant1.crm-service.com -> tenant1
        """
        parts = host.split(".")
        if len(parts) >= 3:
            return parts[0]
        return None
    
    @staticmethod
    def from_header(headers: dict, header_name: str = "X-Tenant-ID") -> Optional[str]:
        """Extract tenant from HTTP header"""
        return headers.get(header_name.lower())
    
    @staticmethod
    def from_token(token_payload: dict) -> Optional[str]:
        """Extract tenant from JWT token payload"""
        return token_payload.get("tenant_id")
    
    @classmethod
    def resolve(cls, host: Optional[str] = None, headers: Optional[dict] = None, 
                token_payload: Optional[dict] = None) -> Optional[str]:
        """
        Resolve tenant using configured strategy
        """
        strategy = os.getenv("TENANT_RESOLUTION_STRATEGY", "subdomain")
        
        if strategy == "subdomain" and host:
            return cls.from_subdomain(host)
        elif strategy == "header" and headers:
            return cls.from_header(headers)
        elif strategy == "token" and token_payload:
            return cls.from_token(token_payload)
        
        return None


def get_tenant_schema(tenant_id: str) -> str:
    """
    Get the schema name for a tenant
    Looks up the schema name from the Tenant model
    """
    try:
        from crm_service.models.tenant import Tenant
        
        try:
            import uuid
            tenant_uuid = uuid.UUID(tenant_id)
            tenant = Tenant.objects.get(id=tenant_uuid)
        except (ValueError, Tenant.DoesNotExist):
            
            tenant = Tenant.objects.get(subdomain=tenant_id)
        return tenant.schema_name
    except Exception:
        # Fallback: generate schema name from tenant_id
        return f"tenant_{tenant_id.replace('-', '_').replace('.', '_')}"


def provision_tenant_schema(schema_name: str) -> bool:
    """
    Create a new schema for a tenant
    Returns True if successful, False otherwise
    
    Args:
        schema_name: The schema name to create (not tenant_id)
    """
    try:
        with connection.cursor() as cursor:
            
            cursor.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}"')
            
            
            
        return True
    except Exception as e:
        print(f"Error provisioning tenant schema: {e}")
        return False

