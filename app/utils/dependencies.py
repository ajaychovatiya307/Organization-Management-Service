"""
FastAPI dependencies for authentication and authorization.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Any
from app.utils.security import security
from app.database import get_database, DatabaseManager
from bson import ObjectId

# HTTP Bearer token scheme
security_scheme = HTTPBearer()


class AuthDependencies:
    """Authentication and authorization dependencies."""
    
    @staticmethod
    async def get_current_admin(
        credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
        db: DatabaseManager = Depends(get_database)
    ) -> Dict[str, Any]:
        """
        Dependency to get the current authenticated admin from JWT token.
        
        Args:
            credentials: HTTP Bearer token credentials
            db: Database manager instance
            
        Returns:
            Dictionary containing admin information
            
        Raises:
            HTTPException: If token is invalid or admin not found
        """
        token = credentials.credentials
        
        # Decode token
        payload = security.decode_access_token(token)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Extract admin_id from token
        admin_id = payload.get("admin_id")
        if admin_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Fetch admin from database
        admins_collection = db.get_admins_collection()
        admin = admins_collection.find_one({"_id": ObjectId(admin_id)})
        
        if admin is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Admin not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Return admin data with string ID
        return {
            "admin_id": str(admin["_id"]),
            "email": admin["email"],
            "organization_id": str(admin["organization_id"])
        }


# Create singleton instance
auth_dependencies = AuthDependencies()


# Export the dependency function
get_current_admin = auth_dependencies.get_current_admin
