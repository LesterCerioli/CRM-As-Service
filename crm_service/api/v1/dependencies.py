from typing import Optional
from fastapi import Depends, Header, Request
from crm_service.core.authentication import decode_access_token
from crm_service.core.exceptions import UnauthorizedError, TenantNotFoundError


async def get_current_tenant(request: Request) -> str:
    """Dependency to get current tenant from request state"""
    tenant_id = getattr(request.state, "tenant_id", None)
    if not tenant_id:
        raise TenantNotFoundError("Tenant not found in request")
    return tenant_id


async def get_current_user(
    request: Request,
    authorization: Optional[str] = Header(None)
) -> dict:
    """Dependency to get current user from JWT token"""
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedError("Missing or invalid authorization header")
    
    token = authorization.split(" ")[1]
    payload = decode_access_token(token)
    
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedError("Invalid token payload")
    
    return {
        "user_id": user_id,
        "tenant_id": payload.get("tenant_id"),
        "email": payload.get("email"),
        "roles": payload.get("roles", []),
    }

