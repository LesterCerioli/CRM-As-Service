
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from crm_service.core.multi_tenancy import TenantResolver, TenantContext, get_tenant_schema
from crm_service.core.exceptions import TenantNotFoundError
from crm_service.core.authentication import decode_access_token


class TenantMiddleware(BaseHTTPMiddleware):
    """Middleware to resolve tenant and set database schema"""
    
    async def dispatch(self, request: Request, call_next):
        
        if request.url.path in ["/", "/health", "/docs", "/openapi.json", "/redoc"]:
            return await call_next(request)
                
        host = request.headers.get("host")
        headers = dict(request.headers)
                
        token_payload = None
        auth_header = request.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            try:
                token = auth_header.split(" ")[1]
                token_payload = decode_access_token(token)
            except Exception:
                pass  
        
        
        tenant_id = TenantResolver.resolve(
            host=host,
            headers=headers,
            token_payload=token_payload
        )
        
        if not tenant_id:
            
            return await call_next(request)
        
        
        tenant_schema = get_tenant_schema(tenant_id)
        
        
        request.state.tenant_id = tenant_id
        request.state.tenant_schema = tenant_schema
        
        
        response = await call_next(request)
        
        return response

