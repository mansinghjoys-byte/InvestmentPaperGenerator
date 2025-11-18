from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import uuid
from auth.jwt_handler import verify_access_token
from database.models import UserRole

security = HTTPBearer()


async def get_current_user(request: Request, credentials: HTTPAuthorizationCredentials) -> dict:
    """Get current user from JWT token"""
    token = credentials.credentials
    payload = verify_access_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get('sub')
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )
    
    return {
        'user_id': uuid.UUID(user_id),
        'email': payload.get('email'),
        'role': payload.get('role'),
        'full_name': payload.get('full_name')
    }


def require_role(required_role: UserRole):
    """Decorator to require specific role"""
    def role_checker(user: dict):
        if user.get('role') != required_role.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return user
    return role_checker


def require_admin(user: dict) -> dict:
    """Require admin role"""
    if user.get('role') != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return user
