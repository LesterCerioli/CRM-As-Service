"""
FastAPI routes for Lead management
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from django.db import transaction
from crm_service.api.v1.dependencies import get_current_tenant, get_current_user
from crm_service.schemas.lead import LeadCreate, LeadUpdate, LeadResponse
from crm_service.models.lead import Lead
from crm_service.core.multi_tenancy import TenantContext

router = APIRouter()


@router.get("/", response_model=List[LeadResponse])
async def list_leads(
    skip: int = 0,
    limit: int = 20,
    status_filter: str = None,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """List all leads for the current tenant"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        queryset = Lead.objects.all()
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        leads = list(queryset[skip:skip + limit])
        return [LeadResponse.model_validate(l) for l in leads]


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: UUID,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Get a specific lead"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            lead = Lead.objects.get(id=lead_id)
            return LeadResponse.model_validate(lead)
        except Lead.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lead not found"
            )


@router.post("/", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(
    lead_data: LeadCreate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Create a new lead"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    import uuid
    from django.contrib.auth.models import User
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            user = User.objects.get(id=current_user["user_id"])
        except User.DoesNotExist:
            user = None
        
        assigned_to = None
        if lead_data.assigned_to:
            try:
                assigned_to = User.objects.get(id=lead_data.assigned_to)
            except User.DoesNotExist:
                pass
        
        with transaction.atomic():
            lead = Lead(
                id=uuid.uuid4(),
                **lead_data.model_dump(exclude={"assigned_to"}, exclude_none=True),
                created_by=user,
                assigned_to=assigned_to
            )
            lead.save()
            return LeadResponse.model_validate(lead)


@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: UUID,
    lead_data: LeadUpdate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Update a lead"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    from django.contrib.auth.models import User
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            lead = Lead.objects.get(id=lead_id)
        except Lead.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lead not found"
            )
        
        update_data = lead_data.model_dump(exclude={"assigned_to"}, exclude_none=True)
        for field, value in update_data.items():
            setattr(lead, field, value)
        
        if lead_data.assigned_to:
            try:
                lead.assigned_to = User.objects.get(id=lead_data.assigned_to)
            except User.DoesNotExist:
                pass
        
        lead.save()
        return LeadResponse.model_validate(lead)


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lead(
    lead_id: UUID,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Delete a lead"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            lead = Lead.objects.get(id=lead_id)
            lead.delete()
        except Lead.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lead not found"
            )

