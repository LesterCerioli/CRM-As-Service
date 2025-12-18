"""
FastAPI routes for Customer management
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from django.db import transaction
from crm_service.api.v1.dependencies import get_current_tenant, get_current_user
from crm_service.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from crm_service.models.customer import Customer
from crm_service.core.multi_tenancy import TenantContext

router = APIRouter()


@router.get("/", response_model=List[CustomerResponse])
async def list_customers(
    skip: int = 0,
    limit: int = 20,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """List all customers for the current tenant"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        customers = list(Customer.objects.all()[skip:skip + limit])
    return [CustomerResponse.model_validate(c) for c in customers]


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: UUID,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Get a specific customer"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            customer = Customer.objects.get(id=customer_id)
            return CustomerResponse.model_validate(customer)
        except Customer.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )


@router.post("/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
async def create_customer(
    customer_data: CustomerCreate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Create a new customer"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    import uuid
    from django.contrib.auth.models import User
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            user = User.objects.get(id=current_user["user_id"])
        except User.DoesNotExist:
            user = None
        
        with transaction.atomic():
            customer = Customer(
                id=uuid.uuid4(),
                **customer_data.model_dump(exclude_none=True),
                created_by=user
            )
            customer.save()
            return CustomerResponse.model_validate(customer)


@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: UUID,
    customer_data: CustomerUpdate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Update a customer"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        update_data = customer_data.model_dump(exclude_none=True)
        for field, value in update_data.items():
            setattr(customer, field, value)
        customer.save()
        
        return CustomerResponse.model_validate(customer)


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_customer(
    customer_id: UUID,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Delete a customer"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            customer = Customer.objects.get(id=customer_id)
            customer.delete()
        except Customer.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )

