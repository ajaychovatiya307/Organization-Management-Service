"""
Authentication service for admin login and JWT token management.
"""
from typing import Optional, Dict, Any
from datetime import timedelta
from fastapi import HTTPException, status
from bson import ObjectId
from app.database import DatabaseManager
from app.models.admin import Admin
from app.utils.security import security
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """Service for authentication and authorization operations."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def login(self, email: str, password: str) -> Dict[str, Any]:
        """
        Authenticate admin and generate JWT token.
        
        Args:
            email: Admin email address
            password: Admin password
            
        Returns:
            Dictionary containing access token and organization info
            
        Raises:
            HTTPException: If credentials are invalid
        """
        try:
            # Find admin by email
            admins_collection = self.db_manager.get_admins_collection()
            admin_doc = admins_collection.find_one({"email": email})
            
            if not admin_doc:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            # Create Admin instance and verify password
            admin = Admin.from_dict(admin_doc)
            if not admin.verify_password(password):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            # Get organization details
            organizations_collection = self.db_manager.get_organizations_collection()
            org_doc = organizations_collection.find_one({"_id": admin.organization_id})
            
            if not org_doc:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Organization not found"
                )
            
            # Create JWT token
            token_data = {
                "admin_id": str(admin._id),
                "organization_id": str(admin.organization_id),
                "email": admin.email
            }
            
            access_token = security.create_access_token(
                data=token_data,
                expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            )
            
            logger.info(f"Admin {email} logged in successfully")
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "organization_name": org_doc["organization_name"],
                "admin_email": admin.email
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error during login for {email}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred during login"
            )
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify and decode JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded token payload if valid, None otherwise
        """
        return security.decode_access_token(token)
    
    def get_admin_by_id(self, admin_id: str) -> Optional[Admin]:
        """
        Get admin by ID.
        
        Args:
            admin_id: Admin ID string
            
        Returns:
            Admin instance if found, None otherwise
        """
        try:
            admins_collection = self.db_manager.get_admins_collection()
            admin_doc = admins_collection.find_one({"_id": ObjectId(admin_id)})
            
            if admin_doc:
                return Admin.from_dict(admin_doc)
            return None
            
        except Exception as e:
            logger.error(f"Error fetching admin {admin_id}: {e}")
            return None
