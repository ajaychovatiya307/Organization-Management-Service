"""
Admin user document model for MongoDB.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from bson import ObjectId
from app.utils.security import security


class Admin:
    """Admin user document model for master database."""
    
    def __init__(
        self,
        email: str,
        hashed_password: str,
        organization_id: ObjectId,
        _id: Optional[ObjectId] = None,
        created_at: Optional[datetime] = None
    ):
        self._id = _id or ObjectId()
        self.email = email
        self.hashed_password = hashed_password
        self.organization_id = organization_id
        self.created_at = created_at or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert admin to dictionary for MongoDB insertion."""
        return {
            "_id": self._id,
            "email": self.email,
            "hashed_password": self.hashed_password,
            "organization_id": self.organization_id,
            "created_at": self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Admin':
        """Create Admin instance from MongoDB document."""
        return cls(
            _id=data.get("_id"),
            email=data["email"],
            hashed_password=data["hashed_password"],
            organization_id=data["organization_id"],
            created_at=data.get("created_at")
        )
    
    @classmethod
    def create_with_password(
        cls,
        email: str,
        plain_password: str,
        organization_id: ObjectId
    ) -> 'Admin':
        """
        Create a new Admin instance with hashed password.
        
        Args:
            email: Admin email address
            plain_password: Plain text password
            organization_id: Associated organization ID
            
        Returns:
            New Admin instance
        """
        hashed_password = security.hash_password(plain_password)
        return cls(
            email=email,
            hashed_password=hashed_password,
            organization_id=organization_id
        )
    
    def verify_password(self, plain_password: str) -> bool:
        """
        Verify a password against the stored hash.
        
        Args:
            plain_password: Plain text password to verify
            
        Returns:
            True if password matches, False otherwise
        """
        return security.verify_password(plain_password, self.hashed_password)
