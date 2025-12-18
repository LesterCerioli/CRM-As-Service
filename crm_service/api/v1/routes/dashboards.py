"""
FastAPI routes for Dashboard management
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from django.db import transaction
from crm_service.api.v1.dependencies import get_current_tenant, get_current_user
from crm_service.schemas.dashboard import (
    DashboardCreate, DashboardUpdate, DashboardResponse,
    WidgetConfigurationCreate, WidgetConfigurationResponse
)
from crm_service.models.dashboard import Dashboard, DashboardWidget
from crm_service.core.multi_tenancy import TenantContext

router = APIRouter()


@router.get("/", response_model=List[DashboardResponse])
async def list_dashboards(
    skip: int = 0,
    limit: int = 20,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """List all dashboards for the current tenant"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    from django.contrib.auth.models import User
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            user = User.objects.get(id=current_user["user_id"])
        except User.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Get user's dashboards (created by or shared with)
        dashboards = Dashboard.objects.filter(
            created_by=user
        ) | Dashboard.objects.filter(
            shared_with=user
        ) | Dashboard.objects.filter(
            is_public=True
        )
        dashboards = dashboards.distinct()[skip:skip + limit]
        
        result = []
        for dashboard in dashboards:
            widgets = DashboardWidget.objects.filter(dashboard=dashboard, is_visible=True)
            dashboard_data = DashboardResponse.model_validate(dashboard)
            dashboard_data.widgets = [WidgetConfigurationResponse.model_validate(w) for w in widgets]
            result.append(dashboard_data)
        
        return result


@router.get("/{dashboard_id}", response_model=DashboardResponse)
async def get_dashboard(
    dashboard_id: UUID,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Get a specific dashboard"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            dashboard = Dashboard.objects.get(id=dashboard_id)
        except Dashboard.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dashboard not found"
            )
        
        widgets = DashboardWidget.objects.filter(dashboard=dashboard, is_visible=True)
        dashboard_data = DashboardResponse.model_validate(dashboard)
        dashboard_data.widgets = [WidgetConfigurationResponse.model_validate(w) for w in widgets]
        return dashboard_data


@router.post("/", response_model=DashboardResponse, status_code=status.HTTP_201_CREATED)
async def create_dashboard(
    dashboard_data: DashboardCreate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Create a new dashboard"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    import uuid
    from django.contrib.auth.models import User
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            user = User.objects.get(id=current_user["user_id"])
        except User.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        with transaction.atomic():
            dashboard = Dashboard(
                id=uuid.uuid4(),
                **dashboard_data.model_dump(exclude_none=True),
                created_by=user
            )
            dashboard.save()
            return DashboardResponse.model_validate(dashboard)


@router.put("/{dashboard_id}", response_model=DashboardResponse)
async def update_dashboard(
    dashboard_id: UUID,
    dashboard_data: DashboardUpdate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Update a dashboard"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            dashboard = Dashboard.objects.get(id=dashboard_id)
        except Dashboard.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dashboard not found"
            )
        
        update_data = dashboard_data.model_dump(exclude_none=True)
        for field, value in update_data.items():
            setattr(dashboard, field, value)
        dashboard.save()
        
        return DashboardResponse.model_validate(dashboard)


@router.post("/{dashboard_id}/widgets", response_model=WidgetConfigurationResponse, status_code=status.HTTP_201_CREATED)
async def add_widget(
    dashboard_id: UUID,
    widget_data: WidgetConfigurationCreate,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Add a widget to a dashboard"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    import uuid
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            dashboard = Dashboard.objects.get(id=dashboard_id)
        except Dashboard.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dashboard not found"
            )
        
        with transaction.atomic():
            widget = DashboardWidget(
                id=uuid.uuid4(),
                dashboard=dashboard,
                **widget_data.model_dump(exclude_none=True)
            )
            widget.save()
            return WidgetConfigurationResponse.model_validate(widget)


@router.delete("/{dashboard_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dashboard(
    dashboard_id: UUID,
    tenant_id: str = Depends(get_current_tenant),
    current_user: dict = Depends(get_current_user),
):
    """Delete a dashboard"""
    from crm_service.core.multi_tenancy import get_tenant_schema
    
    tenant_schema = get_tenant_schema(tenant_id)
    with TenantContext(tenant_schema):
        try:
            dashboard = Dashboard.objects.get(id=dashboard_id)
            dashboard.delete()
        except Dashboard.DoesNotExist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dashboard not found"
            )

