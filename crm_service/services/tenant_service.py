
from typing import Optional
from uuid import UUID
from crm_service.models.tenant import Tenant
from crm_service.core.multi_tenancy import provision_tenant_schema


class TenantService:
        
    @staticmethod
    def create_tenant(name: str, subdomain: Optional[str] = None, 
                     schema_name: Optional[str] = None) -> Tenant:
        """
        Create a new tenant and provision its schema
        
        Args:
            name: Tenant name
            subdomain: Optional subdomain
            schema_name: Optional schema name (auto-generated if not provided)
        
        Returns:
            Created Tenant instance
        """
        import uuid
        
        
        if not schema_name:
            schema_name = f"tenant_{name.lower().replace(' ', '_').replace('-', '_')}"
        
        
        if Tenant.objects.filter(schema_name=schema_name).exists():
            raise ValueError(f"Tenant with schema '{schema_name}' already exists")
        
        
        if not provision_tenant_schema(schema_name):
            raise RuntimeError(f"Failed to provision tenant schema '{schema_name}'")
        
        
        tenant = Tenant(
            id=uuid.uuid4(),
            name=name,
            subdomain=subdomain,
            schema_name=schema_name
        )
        tenant.save()
        
        return tenant
    
    @staticmethod
    def get_tenant_by_id(tenant_id: UUID) -> Optional[Tenant]:
        """Get tenant by ID"""
        try:
            return Tenant.objects.get(id=tenant_id)
        except Tenant.DoesNotExist:
            return None
    
    @staticmethod
    def get_tenant_by_subdomain(subdomain: str) -> Optional[Tenant]:
        """Get tenant by subdomain"""
        try:
            return Tenant.objects.get(subdomain=subdomain)
        except Tenant.DoesNotExist:
            return None

