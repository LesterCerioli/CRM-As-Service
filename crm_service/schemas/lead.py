
from datetime import datetime
from typing import Optional
from uuid import UUID
from decimal import Decimal
from pydantic import BaseModel, EmailStr, Field


class LeadBase(BaseModel):
    
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=20)
    status: str = Field(default="new")
    source: Optional[str] = Field(None, max_length=100)
    estimated_value: Optional[Decimal] = None
    notes: Optional[str] = None


class LeadCreate(LeadBase):
    
    assigned_to: Optional[UUID] = None


class LeadUpdate(BaseModel):
    
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    status: Optional[str] = None
    source: Optional[str] = Field(None, max_length=100)
    estimated_value: Optional[Decimal] = None
    assigned_to: Optional[UUID] = None
    notes: Optional[str] = None


class LeadResponse(LeadBase):
    
    id: UUID
    assigned_to: Optional[UUID] = None
    converted_to_customer: Optional[UUID] = None
    converted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

