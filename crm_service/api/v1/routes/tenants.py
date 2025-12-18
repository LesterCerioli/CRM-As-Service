"""
FastAPI routes for Tenant management
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from crm_service.api.v1.dependencies import get_current_user
from crm_service.models.tenant import Tenant
from crm_service.core.multi_tenancy import provision_tenant_schema

router = APIRouter()


class TenantCreate(BaseModel):
    """Schema for creating a tenant"""
    name: str
    subdomain: str = None
    schema_name: str = None


class TenantResponse(BaseModel):
    """Schema for tenant response"""
    id: UUID
    name: str
    subdomain: str = None
    schema_name: str
    is_active: bool
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


@router.post("/", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    tenant_data: TenantCreate,
    current_user: dict = Depends(get_current_user),
):
    """Create a new tenant (brokerage)"""
    import uuid
    
    # Generate schema name if not provided
    schema_name = tenant_data.schema_name or f"tenant_{tenant_data.name.lower().replace(' ', '_')}"
    
    # Provision the tenant schema
    if not provision_tenant_schema(schema_name):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to provision tenant schema '{schema_name}'"
        )
    
    # Create tenant record in global schema
    tenant = Tenant(
        id=uuid.uuid4(),
        name=tenant_data.name,
        subdomain=tenant_data.subdomain,
        schema_name=schema_name
    )
    tenant.save()
    
    return TenantResponse.model_validate(tenant)


@router.get("/", response_model=List[TenantResponse])
async def list_tenants(
    current_user: dict = Depends(get_current_user),
):
    """List all tenants (admin only)"""
    tenants = Tenant.objects.filter(is_active=True)
    return [TenantResponse.model_validate(t) for t in tenants]


@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: UUID,
    current_user: dict = Depends(get_current_user),
):
    """Get a specific tenant"""
    try:
        tenant = Tenant.objects.get(id=tenant_id)
        return TenantResponse.model_validate(tenant)
    except Tenant.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )

