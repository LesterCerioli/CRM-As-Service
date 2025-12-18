
import os
import django
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "crm_service.settings")
django.setup()

from crm_service.api.middleware import TenantMiddleware
from crm_service.api.v1.routes import (
    customers,
    leads,
    policies,
    dashboards,
    tenants,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
        
    yield
    

app = FastAPI(
    title=os.getenv("API_TITLE", "CRM-As-Service API"),
    version=os.getenv("API_VERSION", "1.0.0"),
    description="Multi-tenant CRM microservice for automobile insurance brokerages",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(TenantMiddleware)

api_v1_prefix = os.getenv("API_V1_PREFIX", "/api/v1")
app.include_router(customers.router, prefix=f"{api_v1_prefix}/customers", tags=["customers"])
app.include_router(leads.router, prefix=f"{api_v1_prefix}/leads", tags=["leads"])
app.include_router(policies.router, prefix=f"{api_v1_prefix}/policies", tags=["policies"])
app.include_router(dashboards.router, prefix=f"{api_v1_prefix}/dashboards", tags=["dashboards"])
app.include_router(tenants.router, prefix=f"{api_v1_prefix}/tenants", tags=["tenants"])


@app.get("/")
async def root():
    
    return {
        "service": "CRM-As-Service",
        "version": "1.0.0",
        "status": "operational",
    }


@app.get("/health")
async def health_check():
    
    return {"status": "healthy"}

