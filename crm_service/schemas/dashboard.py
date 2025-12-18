
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field


class WidgetConfigurationBase(BaseModel):
    
    widget_type: str
    title: str
    position_x: int = Field(default=0, ge=0)
    position_y: int = Field(default=0, ge=0)
    width: int = Field(default=4, ge=1, le=12)
    height: int = Field(default=3, ge=1)
    data_source: Dict[str, Any] = Field(default_factory=dict)
    widget_config: Dict[str, Any] = Field(default_factory=dict)
    is_visible: bool = True


class WidgetConfigurationCreate(WidgetConfigurationBase):
    
    pass


class WidgetConfigurationResponse(WidgetConfigurationBase):
    
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DashboardBase(BaseModel):
    """Base dashboard schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    is_public: bool = False
    layout_config: Dict[str, Any] = Field(default_factory=dict)


class DashboardCreate(DashboardBase):
    """Schema for creating a dashboard"""
    pass


class DashboardUpdate(BaseModel):
    
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    is_public: Optional[bool] = None
    layout_config: Optional[Dict[str, Any]] = None


class DashboardResponse(DashboardBase):
    
    id: UUID
    created_by: UUID
    widgets: List[WidgetConfigurationResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

