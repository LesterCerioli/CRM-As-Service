"""
FastAPI routes for Policy management
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from django.db import transaction
from crm_service.api.v1.dependencies import get_current_tenant, get_current_user
from crm_service.schemas.policy import PolicyCreate, PolicyUpdate, PolicyResponse
from crm_service.models.policy import Policy
from crm_service.core.multi_tenancy import TenantContext

router = APIRouter()


@router.get("/", response_model=List[PolicyResponse])
async def list_policies(
    skip: int = 0,
    limit: int = 20,
    status_filter: str = None,
    customer_id: UUID = None,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """List all policies for the current tenant"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        queryset = Policy.objects.all()
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if customer_id:
            queryset = queryset.filter(customer_id=customer_id)
        policies = list(queryset[skip:skip + limit])
        return [PolicyResponse.model_validate(p) for p in policies]


@router.get("/{policy_id}", response_model=PolicyResponse)
async def get_policy(
    policy_id: UUID,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Get a specific policy"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            policy = Policy.objects.get(id=policy_id)
            return PolicyResponse.model_validate(policy)
        except Policy.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Policy not found"
            )


@router.post("/", response_model=PolicyResponse, status_code=status.HTTP_201_CREATED)
async def create_policy(
    policy_data: PolicyCreate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Create a new policy"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    import uuid
    from crm_service.models.customer import Customer
    from crm_service.models.vehicle import Vehicle
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            customer = Customer.objects.get(id=policy_data.customer_id)
        except Customer.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        vehicle = None
        if policy_data.vehicle_id:
            try:
                vehicle = Vehicle.objects.get(id=policy_data.vehicle_id)
            except Vehicle.DoesNotExist:
                pass
        
        with transaction.atomic():
            policy = Policy(
                id=uuid.uuid4(),
                customer=customer,
                vehicle=vehicle,
                **policy_data.model_dump(exclude={"customer_id", "vehicle_id"}, exclude_none=True)
            )
            policy.save()
            return PolicyResponse.model_validate(policy)


@router.put("/{policy_id}", response_model=PolicyResponse)
async def update_policy(
    policy_id: UUID,
    policy_data: PolicyUpdate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Update a policy"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    from crm_service.models.customer import Customer
    from crm_service.models.vehicle import Vehicle
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            policy = Policy.objects.get(id=policy_id)
        except Policy.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Policy not found"
            )
        
        update_data = policy_data.model_dump(exclude={"customer_id", "vehicle_id"}, exclude_none=True)
        for field, value in update_data.items():
            setattr(policy, field, value)
        
        if policy_data.customer_id:
            try:
                policy.customer = Customer.objects.get(id=policy_data.customer_id)
            except Customer.DoesNotExist:
                pass
        
        if policy_data.vehicle_id is not None:
            if policy_data.vehicle_id:
                try:
                    policy.vehicle = Vehicle.objects.get(id=policy_data.vehicle_id)
                except Vehicle.DoesNotExist:
                    pass
            else:
                policy.vehicle = None
        
        policy.save()
        return PolicyResponse.model_validate(policy)


@router.delete("/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_policy(
    policy_id: UUID,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Delete a policy"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            policy = Policy.objects.get(id=policy_id)
            policy.delete()
        except Policy.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Policy not found"
            )

