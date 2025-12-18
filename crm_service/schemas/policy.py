
from datetime import date, datetime
from typing import Optional
from uuid import UUID
from decimal import Decimal
from pydantic import BaseModel, Field


class PolicyBase(BaseModel):
    
    policy_number: str = Field(..., min_length=1, max_length=50)
    customer_id: UUID
    vehicle_id: Optional[UUID] = None
    policy_type: str
    status: str = Field(default="draft")
    coverage_amount: Optional[Decimal] = None
    premium_amount: Decimal
    deductible: Optional[Decimal] = None
    effective_date: date
    expiration_date: date
    renewal_date: Optional[date] = None
    insurance_provider: Optional[str] = Field(None, max_length=255)
    provider_policy_number: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class PolicyCreate(PolicyBase):
    
    pass


class PolicyUpdate(BaseModel):
    
    policy_number: Optional[str] = Field(None, min_length=1, max_length=50)
    customer_id: Optional[UUID] = None
    vehicle_id: Optional[UUID] = None
    policy_type: Optional[str] = None
    status: Optional[str] = None
    coverage_amount: Optional[Decimal] = None
    premium_amount: Optional[Decimal] = None
    deductible: Optional[Decimal] = None
    effective_date: Optional[date] = None
    expiration_date: Optional[date] = None
    renewal_date: Optional[date] = None
    insurance_provider: Optional[str] = Field(None, max_length=255)
    provider_policy_number: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class PolicyResponse(PolicyBase):
    
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

