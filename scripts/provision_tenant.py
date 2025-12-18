#!/usr/bin/env python

import os
import sys
import django
import uuid


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "crm_service.settings")
django.setup()

from django.db import connection
from crm_service.models.tenant import Tenant
from crm_service.core.multi_tenancy import provision_tenant_schema, get_tenant_schema


def provision_tenant(name: str, subdomain: str = None, schema_name: str = None):
        
    if not schema_name:
        schema_name = f"tenant_{name.lower().replace(' ', '_').replace('-', '_')}"
    
    
    if Tenant.objects.filter(schema_name=schema_name).exists():
        print(f"Tenant with schema '{schema_name}' already exists")
        return None
    
    
    print(f"Provisioning schema '{schema_name}'...")
    if not provision_tenant_schema(schema_name):
        print(f"Failed to provision schema '{schema_name}'")
        return None
    
    
    print(f"Running migrations for schema '{schema_name}'...")
    
    tenant = Tenant(
        id=uuid.uuid4(),
        name=name,
        subdomain=subdomain,
        schema_name=schema_name
    )
    tenant.save()
    
    print(f"Tenant '{name}' provisioned successfully!")
    print(f"  ID: {tenant.id}")
    print(f"  Schema: {schema_name}")
    print(f"  Subdomain: {subdomain or 'N/A'}")
    
    return tenant


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python provision_tenant.py <tenant_name> [subdomain] [schema_name]")
        sys.exit(1)
    
    tenant_name = sys.argv[1]
    subdomain = sys.argv[2] if len(sys.argv) > 2 else None
    schema_name = sys.argv[3] if len(sys.argv) > 3 else None
    
    provision_tenant(tenant_name, subdomain, schema_name)

