"""
Authentication router for admin login endpoint.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth_service import AuthService
from app.database import get_database, DatabaseManager
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["Authentication"])


def get_auth_service(db: DatabaseManager = Depends(get_database)) -> AuthService:
    """Dependency to get AuthService instance."""
    return AuthService(db)


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def admin_login(
    request: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Admin login endpoint.
    
    Authenticates admin credentials and returns a JWT access token.
    
    - **email**: Admin email address
    - **password**: Admin password
    
    Returns:
    - **access_token**: JWT token for authenticated requests
    - **token_type**: Token type (bearer)
    - **organization_name**: Name of the admin's organization
    - **admin_email**: Admin email address
    """
    try:
        result = auth_service.login(request.email, request.password)
        return TokenResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during login: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred"
        )
